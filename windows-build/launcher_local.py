"""Cirrus Redact — lokalni Windows launcher (osebna/lokalna uporaba).

- Brez licenciranja, brez spletnih storitev, brez analitike.
- Vse ostane lokalno: model, Tesseract OCR in UI so v paketu.
- Backend posluša samo na 127.0.0.1; UI se odpre v privzetem brskalniku.
"""
import os
import socket
import sys
import threading
import time
import webbrowser
from pathlib import Path

# GLiNER2 izpisuje emoji; Windows konzola privzeto uporablja cp1252.
for _stream in (sys.stdout, sys.stderr):
    if _stream is not None and hasattr(_stream, "reconfigure"):
        _stream.reconfigure(encoding="utf-8", errors="replace")

BUNDLE_DIR = Path(sys.executable).resolve().parent
INTERNAL_DIR = BUNDLE_DIR / "_internal"

# Delovna mapa mora vsebovati static/ (app.py jo montira relativno).
os.chdir(INTERNAL_DIR)

# Lokalni viri iz paketa.
os.environ["PYTHONIOENCODING"] = "utf-8"
os.environ["HF_HOME"] = str(INTERNAL_DIR / "hf_cache")
os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"
_tess_dir = INTERNAL_DIR / "tesseract-bin"
os.environ["PATH"] = str(_tess_dir) + os.pathsep + os.environ.get("PATH", "")

import pytesseract  # noqa: E402

pytesseract.pytesseract.tesseract_cmd = str(_tess_dir / "tesseract.exe")


def _free_port(preferred: int = 8000) -> int:
    for port in (preferred, 8001, 8010, 8123):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            try:
                s.bind(("127.0.0.1", port))
                return port
            except OSError:
                continue
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def main() -> None:
    print("Cirrus Redact — lokalna različica (osebna uporaba)")
    print("Model se nalaga; prvi zagon lahko traja 1-3 minute ...")

    import uvicorn  # noqa: E402
    import app as app_module  # noqa: E402  (ob uvozu se naložita model in spaCy)

    port = _free_port()
    config = uvicorn.Config(
        app_module.app,
        host="127.0.0.1",
        port=port,
        log_level="warning",
    )
    server = uvicorn.Server(config)
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()

    url = f"http://127.0.0.1:{port}/"
    deadline = time.time() + 600
    while time.time() < deadline:
        if server.started:
            break
        if not thread.is_alive():
            print("Strežnik se je nepričakovano ustavil.")
            sys.exit(1)
        time.sleep(0.5)

    print(f"Cirrus Redact teče na {url}")
    print("Zapri to okno (Ctrl+C) za konec.")
    webbrowser.open(url)

    try:
        while thread.is_alive():
            thread.join(timeout=1.0)
    except KeyboardInterrupt:
        print("Ustavljam ...")
        server.should_exit = True
        thread.join(timeout=10)


if __name__ == "__main__":
    main()
