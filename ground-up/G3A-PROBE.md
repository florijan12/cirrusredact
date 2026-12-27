# G3A probe — run app from unpacked official runtime + wheels (no PyInstaller)

Date: 2026-12-25
Venv: ground-up/venv (CPython 3.11.9, 85 pinned hash-verified packages)
Result: **PASS**

## Method
Launched the real FastAPI app (`app.py`) from the plain unpacked venv, i.e.
candidate A layout (official interpreter + official wheel contents), with:
- absolute validated interpreter path in the venv,
- empty fixed CWD (throwaway temp dir), then repo root for the static mount,
- scrubbed ambient `PYTHON*` vars (`-I` isolation + explicit env scrub),
- offline HF (`HF_HOME`, `HF_HUB_OFFLINE=1`, `TRANSFORMERS_OFFLINE=1`),
- model cache `martinkorelic/rudar-gliner2-sl-pii` (snapshot
  `ad9a7e7d5c5295b2390b36a4d6f8a4c3d2af41d6`) provided from the user HF cache.

## Verified behavior
- All 14 heavy ML modules imported cleanly (numpy, PIL, fitz, pytesseract,
  spacy, fastapi, pydantic, torch, transformers, tokenizers, sentencepiece,
  onnxruntime, peft, gliner2) under `-I` isolation. The stack did not need
  PyInstaller Analysis/hooks/collectors to resolve from unpacked wheels.
- `import app` succeeded; GLiNER2 model loaded (mdeberta-v3-base encoder,
  count_lstm), spaCy blank fallback used (no sl_core_news_sm in venv, app
  gracefully falls back to `spacy.blank("sl")`).
- uvicorn started; `GET /` → 200, `GET /static/index.html` → 200. (404 on
  `/static/script.js` was a probe-invented path; the repo has no such file.)

## Blocking defects found and fixed during the probe
1. **torch 2.16.0+cpu regression**: `module 'torch.jit' has no attribute 'script'`.
   transformers 4.57.6 `modeling_deberta_v2.py` uses `@torch.jit.script`; torch
   2.16.0 removed it. Fixed by pinning `torch==2.15.0+cpu` (verified
   `hasattr(torch.jit,'script')==True`; 2.14.0 also OK). This is why the
   original uv resolution must be end-to-end probed, not just hashed.
2. **Console encoding**: gliner2 prints an emoji; cp1252 stdout raised
   UnicodeEncodeError. The app's launcher already reconfigures std streams to
   utf-8; the packaged launcher must do the same (it does).

## Significance for candidate A
The documented application stack **runs unchanged from a plain unpacked official
runtime + wheel contents**, without PyInstaller. Combined with the native import
inventory (fully self-contained, 0 unresolved DLLs), this establishes candidate A
as functionally viable at the probe level. It does NOT require running any
third-party code during a packaging step, and it does NOT need software like
PyInstaller Analysis whose collectors execute target code.

## Remaining before any build/package decision
- Full functional test of an actual redaction/OCR/PDF request offline
  (the HTTP-200 probe did not exercise a redaction payload).
- Tesseract + `slv.traineddata` must be bundled (absent here); its path/loading
  must behave offline identically.
- Decide the real distribution shape (folder bundle + start script vs single
  exe) — candidate A favors a folder + reviewed launcher.
- Licensing/redistribution, MSVC vendored-DLL status, Corresponding Source,
  clean-machine matrix, second build, publication gates remain separate and
  NOT approved.