# Native desktop window (no browser tab)

Date: 2026-12-27
Status: **works**

## What changed
The app no longer opens an external browser. A native desktop window hosts the
UI via **Edge WebView2** (pywebview 6.2.1, pythonnet 3.2.1), pointing at the
FastAPI backend on loopback. The result is a real Windows window with its own
taskbar entry and title ("Cirrus Redact"), not a browser tab.

## Launcher
`windows-build/native_launcher.py` (bundled into `_internal/launcher.py`):
- scrubs ambient `PYTHON*`, sets offline HF + bundled tesseract
- starts uvicorn on a free loopback port in a thread
- `webview.create_window("Cirrus Redact", url=..., 1280x860, min 960x640)`
- `webview.start()` (Edge WebView2 backend, dependency-embedded)

## New bundled packages (added to ground-up venv + bundle)
pywebview 6.2.1, pythonnet 3.2.1, clr-loader 0.3.1, bottle 0.13.5,
proxy-tools 0.1.0. These ship application-local under the bundle's site-packages.

## Verified on the packaged bundle (not the dev venv)
- Window opens as a real "Cirrus Redact" (Python) desktop window, 1600x1075,
  rendered UI (the HTML UI loads inside WebView2).
- Backend serves `/` (HTTP 200, correct UI HTML).
- `POST /redact/text` through the running native process returns correct
  redaction: `<NAME_GIVEN> <NAME_FAMILY>`, `<SSN>`, `<PHONE_NUMBER>`,
  `<EMAIL_ADDRESS>`, `<IBAN_CODE>`.

## Defects found & fixed
1. Copied `pywebview-*.dist-info` but not the `webview/` package + `clr.py`
   + pythonnet runtime DLL. The recipe copies the whole site-packages tree, so a
   fresh build gets them; this analysis only identified the missing modules for
   the already-built dist.
2. `os.chdir()` before `import webview` made pywebview's `get_app_root()` (from
   `realpath(argv[0])`) resolve a wrong `_internal/_internal` path. Avoided by
   not relying on it (launch via absolute path) + correct `sys.path`.

## Caveats
- WebView2 runtime must be present on the client (built into Windows 11;
  Evergreen runtime needed on Windows 10). This is a separate runtime
  prerequisite, not bundled.
- Still a localhost-server + embedded-WebView2 architecture; fine for a native
  window and Store MSIX, but READ-ONLY package-tree concerns under MSIX remain
  (model cache / tesseract live in the package).
- The webview stack adds ~15 MB to the bundle.
- Not independently reviewed; publication gates still open.