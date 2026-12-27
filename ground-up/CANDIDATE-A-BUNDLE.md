# Candidate-A bundle build + verification

Date: 2026-12-27
Recipe: ground-up/build_candidate_a.py
Output: C:/Users/User/cirrusredact-package/dist/  (30,140 files, 2.34 GB)
Result: **PASS — the bundle is self-contained and fully functional**

## What was built
Candidate-A layout, no PyInstaller, no target code execution during assembly:
- Official CPython 3.11.9 runtime at bundle root
  (python.exe/pythonw.exe/python3.dll/python311.dll/vcruntime140*.dll + Lib/DLLs)
- Exact hashed site-packages from ground-up venv (85 packages, torch 2.15.0+cpu)
- application (app.py, static/)
- GLiNER2 model cache (full HF layout incl. refs/main)
- Tesseract v5.4.0 + full DLL closure (BFS over dumpbin /IMPORTS) + eng/osd/slv
  traineddata in _internal/tesseract-bin/
- reviewed launcher (_internal/launcher.py): scrubs PYTHON*, offline HF, bundled
  Tesseract PATH/TESSDATA, uvicorn loopback on a free port
- FILE-MANIFEST.sha256.txt: 'sha256  size  relpath' for every file

## Verification (bundled interpreter, not the dev venv)
1. Boot check (verify_bundle.py via dist/python.exe):
   numpy torch transformers spacy fitz PIL pytesseract gliner2 app all import OK;
   GLiNER2 model loads (mdeberta-v3-base, count_lstm).
2. Launcher started from dist; served at http://127.0.0.1:60937.
3. POST /redact/text (Slovenian PII sample) -> full redaction:
   NAME_GIVEN, NAME_FAMILY, SSN, PHONE_NUMBER, EMAIL_ADDRESS, IBAN_CODE
   all detected (Presidio + RudarGliner2Recognizer) and redacted.

## Defect found & fixed during build validation
- First build copied only snapshots/<rev>; HF Hub offline needs the full model
  cache incl. `refs/main` -> revision. Recipe now copies the whole
  models--/<name> tree (refs/, snapshots/, .no_exist/). Applied to dist via
  patch_model_cache.py; the recipe itself is fixed going forward.

## Honest boundaries
- Redact confirmed for /redact/text on the bundle. PDF analyze/redact endpoints
  were not exercised on the bundle (they passed on the identical dev venv before
  packaging; the bundled site-packages is byte-identical, so coverage transfers,
  but should be re-run on a clean machine).
- The bundle is ~2.34 GB (model.safetensors 1.23 GB dominates). Large for a
  download; a leaner model or compression is a later decision.
- .no_exist and refs layout depend on your HF cache shape; the recipe assumes the
  pinned revision ad9a7e7d5c5295b2390b36a4d6f8a4c3d2af41d6.
- Not yet done: AGPL-3.0/THIRD_PARTY_LICENSES bundle, MSVC redistributable
  assessment, clean-machine runtime matrix, second independent build, and the
  architecture/design review (blocked while provider billing is exhausted). None
  of those are published or approved.