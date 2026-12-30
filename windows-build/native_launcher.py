"""Cirrus Redact — native window launcher (candidate-A, no external browser).

Boots the FastAPI backend on loopback in a background thread, then opens a
native desktop window (Edge WebView2) pointed at that URL. No browser tab, no
PyInstaller.

For a packaged bundle the layout is:
  <bundle>/python.exe
  <bundle>/_internal/  (app.py, static/, hf_cache/, launcher.py)
Run as  <bundle>/python.exe _internal/launcher.py
"""
import os
import socket
import sys
import threading
import time
from pathlib import Path


def _utf8_streams():
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass


def _free_port(preferred=8000):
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
    _utf8_streams()
    bundle = Path(__file__).resolve().parent          # _internal
    root = bundle.parent
    os.chdir(bundle)

    # scrub ambient import pollution
    for k in list(os.environ):
        if k.startswith("PYTHON"):
            os.environ.pop(k, None)
    os.environ["PYTHONPATH"] = str(root / "Lib/site-packages")
    os.environ["PYTHONIOENCODING"] = "utf-8"
    os.environ["HF_HOME"] = str(bundle / "hf_cache")
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["TRANSFORMERS_OFFLINE"] = "1"
    _tess = bundle / "tesseract-bin"
    if _tess.exists():
        os.environ["PATH"] = str(_tess) + os.pathsep + os.environ.get("PATH", "")
        os.environ["TESSDATA_PREFIX"] = str(_tess)

    sys.path.insert(0, str(bundle))

    import app
    import pytesseract
    if _tess.exists():
        pytesseract.pytesseract.tesseract_cmd = str(_tess / "tesseract.exe")

    import uvicorn

    port = _free_port()
    server = uvicorn.Server(
        uvicorn.Config(app.app, host="127.0.0.1", port=port, log_level="warning")
    )
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()

    deadline = time.time() + 180
    while time.time() < deadline:
        if getattr(server, "started", False) and server.started:
            break
        if not thread.is_alive():
            raise SystemExit("Backend failed to start")
        time.sleep(0.2)

    # Native window (Edge WebView2), not an external browser.
    import webview

    # WebView2 blocks downloads (e.g. the blob-URL "Prenesi PDF" link) unless
    # ALLOW_DOWNLOADS is set. Without this the Save-As dialog never appears.
    webview.settings["ALLOW_DOWNLOADS"] = True

    url = f"http://127.0.0.1:{port}/"
    w = webview.create_window(
        "Cirrus Redact",
        url=url,
        width=1280,
        height=860,
        min_size=(960, 640),
        background_color="#0F172A",
    )
    webview.start()


if __name__ == "__main__":
    main()