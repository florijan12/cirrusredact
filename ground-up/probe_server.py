import sys, os, threading, time
for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        try:
            _s.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
os.environ["HF_HOME"] = r"C:/Users/User/.cache/huggingface"
os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"
os.environ["PYTHONIOENCODING"] = "utf-8"
# tesseract config (mirrors launcher): bundled-style dir + slv tessdata
_TESS = r"C:/Users/User/AppData/Local/Programs/Tesseract-OCR"
_TD = r"C:/Users/User/cirrusredact-main/ground-up/probe_tessdata"
os.environ["TESSDATA_PREFIX"] = _TD
os.environ["PATH"] = _TESS + os.pathsep + os.environ.get("PATH", "")
import pytesseract
pytesseract.pytesseract.tesseract_cmd = str(_TESS + "/tesseract.exe")
sys.path.insert(0, r"C:/Users/User/cirrusredact-main")

ready = r"C:/Users/User/cirrusredact-main/ground-up/server_ready.txt"
import app, uvicorn

port = 8140
server = uvicorn.Server(uvicorn.Config(app.app, host="127.0.0.1", port=port, log_level="error"))
th = threading.Thread(target=server.run, daemon=True)
th.start()
deadline = time.time() + 180
started = False
while time.time() < deadline:
    if getattr(server, "started", False) and server.started:
        started = True
        break
    if not th.is_alive():
        break
    time.sleep(0.3)
with open(ready, "w") as f:
    f.write("READY\n" if started else "FAIL\n")
print("SERVER_READY" if started else "SERVER_FAIL")
try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    pass