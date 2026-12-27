"""Inventory license material in the installed site-packages.

Walks every package .dist-info and source dir, unions the license/copying files
found, and writes a manifest (package -> license files) for inclusion in the
bundle's THIRD_PARTY_LICENSES. This is a per-file copy, preserving upstream text.
"""
import json, os, shutil
from pathlib import Path

SRC = Path(r"C:/Users/User/cirrusredact-main/ground-up/venv/Lib/site-packages")
OUT = Path(r"C:/Users/User/cirrusredact-package/third-party-licenses")
OUT.mkdir(parents=True, exist_ok=True)

KEYWORDS = ("license", "licence", "licenses", "copying", "notice", "copyright")

found = []
for root, dirs, files in os.walk(SRC):
    # skip the big package data trees we don't want to duplicate exhaustively
    depth = root[len(str(SRC)):].count(os.sep)
    for f in files:
        low = f.lower()
        is_key = any(k in low for k in KEYWORDS) and f.split(".")[-1].lower() in \
                 ("txt", "md", "rst", "", "license", "licence")
        if is_key:
            p = Path(root) / f
            rel = p.relative_to(SRC)
            found.append((str(rel), p.stat().st_size))

# dedupe by content hash and copy each unique text
import hashlib
seen = {}
manifest = []
for rel, size in sorted(found):
    p = SRC / rel
    if size > 1_000_000:
        continue  # skip huge files (data misclassified)
    h = hashlib.sha256(p.read_bytes()).hexdigest()
    if h in seen:
        # same content already copied under another name; note alias
        manifest.append({"path": rel, "dedup": seen[h]})
        continue
    seen[h] = rel
    safe = rel.replace(os.sep, "_").replace("/", "_")
    tgt = OUT / safe
    shutil.copy2(p, tgt)
    manifest.append({"path": rel, "copy": safe, "sha256": h, "bytes": size})

with open(OUT / "_LICENSE-MANIFEST.json", "w", encoding="utf-8") as f:
    json.dump(manifest, f, indent=2)

print(f"{len(found)} license files found, {len(manifest)} manifest entries, {len(seen)} unique texts")
for m in manifest[:40]:
    print(" ", m["path"], "->", m.get("copy", "DEDUP of " + m["dedup"]))