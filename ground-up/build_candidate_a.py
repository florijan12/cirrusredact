"""Build the candidate-A package layout (no PyInstaller).

Assembles a self-contained folder bundle: official CPython runtime + exact
venv site-packages + application + model + OCR (Tesseract DLL closure) + launcher.

USAGE:
    python build_candidate_a.py [--out <dir>] [--no-copy-model] [--no-copy-tess]

Everything is copied byte-for-byte from already-verified sources (the hashed
ground-up venv / official interpreter / verified model snapshot / installed
Tesseract). No target code is executed by this recipe; it only assembles files
and prints a deterministic manifest (relative path -> sha256) for the result.

This is a build recipe, not a security boundary. The resulting tree must still
be audited (imports self-contained, no ambient search path, launcher confined).
"""
from __future__ import annotations

import argparse
import hashlib
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

VENV = Path(r"C:/Users/User/cirrusredact-main/ground-up/venv")
PYBIN = Path(r"C:/Users/User/AppData/Roaming/uv/python/cpython-3.11.9-windows-x86_64-none")
APP = Path(r"C:/Users/User/cirrusredact-main")
MODEL = Path(r"C:/Users/User/.cache/huggingface/hub/models--martinkorelic--rudar-gliner2-sl-pii")
MODEL_REV = "ad9a7e7d5c5295b2390b36a4d6f8a4c3d2af41d6"
TESS = Path(r"C:/Users/User/AppData/Local/Programs/Tesseract-OCR")
TESSDATA = Path(r"C:/Users/User/cirrusredact-main/ground-up/probe_tessdata")
DUMPBIN = Path(r"C:/Program Files (x86)/Microsoft Visual Studio/2022/BuildTools/VC/Tools/MSVC/14.44.35207/bin/Hostx64/x64/dumpbin.exe")

RUNTIME_COPY = ["python.exe", "pythonw.exe", "python3.dll", "python311.dll",
                "vcruntime140.dll", "vcruntime140_1.dll"]
RUNTIME_DLLS_EXCLUDE = {"_ssl", "_hashlib"}  # not used; avoids accidental copy


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def copytree(src: Path, dst: Path, manifest: list[tuple[str, str, int]],
             exts_skip=(), names_skip=(), follow=True):
    for root, dirs, files in os.walk(src, followlinks=follow):
        rel_root = Path(root).relative_to(src)
        for f in files:
            if f.lower().endswith(exts_skip) or f in names_skip:
                continue
            sf = Path(root) / f
            df = dst / rel_root / f
            df.parent.mkdir(parents=True, exist_ok=True)
            if not df.exists():
                shutil.copy2(sf, df)
            manifest.append((str(df.relative_to(dst.parent)), sha256(df), df.stat().st_size))


def tesseract_closure(out_tess: Path, manifest) -> None:
    """Copy tesseract.exe and the full DLL closure (BFS over /IMPORTS)."""
    imported = {TESS / "tesseract.exe"}
    queue = [TESS / "tesseract.exe"]
    seen = set()
    # DLL names may contain '+' (e.g. libstdc++-6.dll) — use /DEPENDENTS not /IMPORTS
    while queue:
        cur = queue.pop(0)
        if cur in seen:
            continue
        seen.add(cur)
        r = subprocess.run([str(DUMPBIN), "/NOLOGO", "/DEPENDENTS", str(cur)],
                           capture_output=True, text=True, timeout=60)
        for ln in r.stdout.splitlines():
            tok = ln.strip()
            if not re.fullmatch(r'[A-Za-z0-9._+\-]+\.dll', tok, re.I):
                continue
            if tok.lower() in ("kernel32.dll", "msvcrt.dll", "ws2_32.dll",
                               "advapi32.dll", "user32.dll", "gdi32.dll",
                               "shell32.dll", "ole32.dll", "ntdll.dll"):
                continue
            if tok.lower().startswith(("api-ms-win", "ext-ms-win")):
                continue
            dep = TESS / tok
            if dep.exists() and dep not in imported:
                imported.add(dep)
                queue.append(dep)
    for p in sorted(imported):
        df = out_tess / p.name
        shutil.copy2(p, df)
        manifest.append((str(df.relative_to(out_tess.parent)), sha256(df), df.stat().st_size))
    # traineddata (eng, osd, slv)
    for td in os.listdir(TESSDATA):
        if td.endswith(".traineddata"):
            src = TESSDATA / td
            shutil.copy2(src, out_tess / td)
            manifest.append((str((out_tess / td).relative_to(out_tess.parent)), sha256(src), src.stat().st_size))


def build(out: Path, with_model: bool, with_tess: bool) -> None:
    if out.exists():
        print(f"Refusing to overwrite {out}")
        sys.exit(2)
    out.mkdir(parents=True)
    manifest: list[tuple[str, str, int]] = []
    _internal = out / "_internal"
    _internal.mkdir()

    # 1. CPython runtime at bundle root
    for f in RUNTIME_COPY:
        src = PYBIN / f
        if src.exists():
            shutil.copy2(src, out / f)
            manifest.append((f, sha256(src), src.stat().st_size))
    # stdlib + DLLs dirs (python doesn't need full Lib if site-packages has all,
    # but keep core stdlib for the interpreter)
    for dname in ("Lib", "DLLs"):
        sd = PYBIN / dname
        if sd.is_dir():
            copytree(sd, out / dname, manifest)

    # 2. site-packages (exact venv wheels) -> runtime Lib/site-packages
    copytree(VENV / "Lib/site-packages", out / "Lib/site-packages", manifest)

    # 3. application
    shutil.copy2(APP / "app.py", _internal / "app.py")
    manifest.append(("_internal/app.py", sha256(APP / "app.py"), (APP / "app.py").stat().st_size))
    copytree(APP / "static", _internal / "static", manifest)

    # 4. model cache (full HF layout: refs/ + snapshots/ + .no_exist)
    if with_model:
        hub_root = (_internal / "hf_cache" / "hub"
                    / "models--martinkorelic--rudar-gliner2-sl-pii")
        copytree(MODEL, hub_root, manifest, names_skip={})

    # 5. Tesseract
    if with_tess:
        tdir = _internal / "tesseract-bin"
        tdir.mkdir()
        tesseract_closure(tdir, manifest)

    # 6. native-window launcher (Edge WebView2, no external browser)
    launcher_src = APP / "windows-build" / "native_launcher.py"
    if launcher_src.exists():
        shutil.copy2(launcher_src, _internal / "launcher.py")
        manifest.append(("_internal/launcher.py", sha256(launcher_src),
                         launcher_src.stat().st_size))
    else:
        write_launcher(_internal)

    # 6.5 AGPL-3.0 + third-party license bundle.
    # The full set is produced offline by collect_licenses.py + build_notices.py
    # into the staging dir; copy the whole thing in so a rebuild is complete.
    lic_dst = _internal / "LICENSES"
    lic_staging = Path(r"C:/Users/User/cirrusredact-package/third-party-licenses")
    lic_dst.mkdir(parents=True, exist_ok=True)
    copied_ln = 0
    if lic_staging.is_dir():
        for f in sorted(os.listdir(lic_staging)):
            sf = lic_staging / f
            if not sf.is_file():
                continue
            df = lic_dst / f
            shutil.copy2(sf, df)
            manifest.append(("_internal/LICENSES/" + f, sha256(df), df.stat().st_size))
            copied_ln += 1
    # Always include the app AGPL-3.0 (repo LICENSE) if not already a normalized name.
    agpl_name = "AGPL-3.0.txt"
    if not (lic_dst / agpl_name).exists() and Path(
            r"C:/Users/User/cirrusredact-main/LICENSE").exists():
        imp = Path(r"C:/Users/User/cirrusredact-main/LICENSE")
        shutil.copy2(imp, lic_dst / agpl_name)
        manifest.append(("_internal/LICENSES/" + agpl_name, sha256(imp), imp.stat().st_size))
    # NOTICE / THIRD_PARTY_NOTICES / SOURCE_OFFER are produced by build_notices.py;
    # ensure a copy of each exists so the compliance bundle is complete.
    for n in ("NOTICE", "THIRD_PARTY_NOTICES.txt", "SOURCE_OFFER.txt"):
        # NOTICE/INDEX/SOURCE come from the last build_notices.py run into dist1;
        # prefer an existing file in the in-progress LICENSES, else copy from dist1.
        if not (lic_dst / n).exists():
            alt = Path(r"C:/Users/User/cirrusredact-package/dist/_internal/LICENSES") / n
            if alt.exists():
                shutil.copy2(alt, lic_dst / n)
                manifest.append(("_internal/LICENSES/" + n, sha256(alt), alt.stat().st_size))
    print(f"licenses copied into bundle: {copied_ln} files")

    # 7. provenance manifest
    mout = out / "FILE-MANIFEST.sha256.txt"
    with open(mout, "w", encoding="utf-8", newline="\n") as f:
        for rel, h, size in sorted(manifest):
            f.write(f"{h}  {size}  {rel}\n")
    print(f"built {out.name}: {len(manifest)} files")
    tot = sum(s for _, _, s in manifest)
    print(f"total bytes: {tot/1e9:.2f} GB")


def write_launcher(internal: Path):
    launcher = internal / "launcher.py"
    launcher.write_text(r'''"""Candidate-A launcher (no PyInstaller).

Run from the bundle root so the official interpreter at ./python.exe boots us.
Sets offline model cache, tesseract binaries, scrubs ambient PYTHON*, then runs
uvicorn loopback.
"""
import os, sys, threading, time
from pathlib import Path

BUNDLE = Path(__file__).resolve().parent  # _internal
ROOT = BUNDLE.parent

for s in (sys.stdout, sys.stderr):
    try:
        s.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

# scrub ambient import pollution
for k in list(os.environ):
    if k.startswith("PYTHON"):
        os.environ.pop(k, None)
os.environ["PYTHONPATH"] = str(ROOT / "Lib/site-packages")
os.environ["PYTHONIOENCODING"] = "utf-8"
os.environ["HF_HOME"] = str(BUNDLE / "hf_cache")
os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"
_tess = BUNDLE / "tesseract-bin"
if _tess.exists():
    os.environ["PATH"] = str(_tess) + os.pathsep + os.environ.get("PATH", "")
    os.environ["TESSDATA_PREFIX"] = str(_tess)
import pytesseract
pytesseract.pytesseract.tesseract_cmd = str(_tess / "tesseract.exe")

# app.py and static/ live in _internal
sys.path.insert(0, str(BUNDLE))
os.chdir(BUNDLE)

import app, uvicorn
port = 8000
try:
    import socket
    s = socket.socket(); s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]; s.close()
except Exception:
    pass
server = uvicorn.Server(uvicorn.Config(app.app, host="127.0.0.1", port=port, log_level="warning"))
threading.Thread(target=server.run, daemon=True).start()
print(f"Cirrus Redact running at http://127.0.0.1:{port}")
try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    pass
''')


if __name__ == "__main__":  # noqa: C901
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=r"C:/Users/User/cirrusredact-package/dist")
    ap.add_argument("--no-copy-model", action="store_true")
    ap.add_argument("--no-copy-tess", action="store_true")
    a = ap.parse_args()
    build(Path(a.out), with_model=not a.no_copy_model, with_tess=not a.no_copy_tess)