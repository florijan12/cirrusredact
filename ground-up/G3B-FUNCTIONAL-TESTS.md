# G3B — offline functional tests of the unpacked app (candidate A)

Date: 2026-12-25
Stack: ground-up/venv (CPython 3.11.9, 85 hash-pinned packages, torch 2.15.0+cpu)
Server: uvicorn via probe_server.py, scrubbed env, `-I` isolation, offline HF,
        model cache `martinkorelic/rudar-gliner2-sl-pii` snapshot `ad9a7e7d...`
OCR:   Tesseract v5.4.0 (bundled-style PATH + tesseract_cmd)
        + `slv.traineddata` (official tessdata, SHA-256 `4ef3d3ff425aaf29...`)
        + `eng.traineddata`, `osd.traineddata`
Result: **ALL PASS (offline)**

## 1. /redact/text — pass
Slovenian plain-text sample with 12 entities. Redacted output (all scores 0.85-1.00):
- EMAIL_ADDRESS, SSN, IBAN_CODE, PHONE_NUMBER, TAX_ID, LICENSE_PLATE,
  LOCATION_ADDRESS, LOCATION_ZIP, LOCATION_CITY, NAME_FAMILY
The Presidio regex recognizers + GLiNER2 recognizer all fire; spaCy `blank("sl")`
fallback is used (no sl_core_news_sm present) without error.

## 2. /analyze/pdf (scanned, image-only PDF) — pass, 5.4s
Generated a scanned-style PDF (rasterized page, NO text layer, forces OCR path).
`is_scanned: true`. Detected 9 items with pseudonym aliases:
- SSN `1502997500214`→[EMSO_1], IBAN→[TRR_1], LOCATION_ADDRESS→[NASLOV_1],
  LOCATION_ZIP→[POSTA_1], PERSON `Janez Novak`→[OSEBA_1],
  LOCATION_CITY→[KRAJ_1], ORGANIZATION→[ORGANIZACIJA_1],
  PHONE_NUMBER→[TELEFON_1], plus an OCR-imperfect SSN text
Expected OCR imperfections (e.g. `r386 ...` for phone, `Sl123456r8`) are the
normal Tesseract reading of the synthetic render, not app errors.

## Artifacts
- g3a_scanned.pdf — 1.08 MB image-only PDF used for the OCR test
- probe_tessdata/ — eng, osd, slv.traineddata for OCR
- probe_server.py — the probe server (scrubbed env, offline, OCR-configured)

## Significance for candidate A
The full documented application stack — GLiNER2 model, Presidio, spaCy,
PyMuPDF, Pillow, Tesseract Slovenian OCR — **functions offline from a plain
unpacked official runtime + wheel contents**, exactly the candidate-A layout,
with NO PyInstaller and NO third-party code executed during packaging.

## Still not done / not claimed
- Redact/PDF-output endpoints (redact/pdf, custom) were not exercised; only
  analyze paths + text redaction.
- Packaging itself (layout, launcher, staging, install) not built.
- Licensing of the vendored MSVC runtime DLLs, traineddata license, Tesseract
  provenance, clean-machine runtime matrix, second build, and publication
  remain separate, NOT approved.
- These were local probes on the dev machine, not an isolated clean machine.