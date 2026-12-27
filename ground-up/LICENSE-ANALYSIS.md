# Cirrus Redact — third-party license & redistribution analysis (ground-up)

Date: 2026-12-25
Set: ground-up/requirements.lock (85 pkgs), torst 2.15.0+cpu, tesseract + slv/eng
traineddata, model `martinkorelic/rudar-gliner2-sl-pii` @ ad9a7e7d5c5295b2390b36a4d6f8a4c3d2af41d6
Status: **DECISION MADE (user, 2026-12-25): AGPL-3.0 for the whole app, commercial
use allowed.** This explicitly reverses the earlier "ok for distribution, but no
for comercial use" standing requirement. Requires a full Corresponding Source
offer under AGPL-3.0 for the distributed bundle. Option 1 below is selected.

## Third-party license inventory (verified from installed artifacts / upstream)

| Component | License | Verdict for redistribution |
|---|---|---|
| torch 2.15.0+cpu | BSD-3-Clause (PyTorch) + bundled MIT/BSD/Apache/Boost third-party | Compatible (notice + license text) |
| transformers 4.57.6 | Apache-2.0 | Compatible |
| gliner2 2.0.0 | Apache-2.0 | Compatible |
| spacy + spacy-legacy + spacy-loggers | MIT | Compatible |
| presidio (analyzer/anonymizer) | MIT (GitHub) | Compatible |
| peft | Apache-2.0 | Compatible |
| numpy 2.4.6 | BSD-3-Clause + bundled third-party | Compatible (many notices) |
| sentencepiece | Apache-2.0 | Compatible |
| onnxruntime | MIT | Compatible |
| pillow | PIL/HPND-style (permissive) | Compatible |
| pytesseract | Apache-2.0 | Compatible |
| fastapi / uvicorn / python-multipart | MIT | Compatible |
| model (rudar-gliner2-sl-pii) | **Apache-2.0** (HuggingFace card @ pinned rev) | Compatible |
| Tesseract 5.4.0 | Apache-2.0 | Compatible |
| tessdata (eng, slv) | **Apache-2.0** | Compatible |
| **PyMuPDF (fitz) 2.3** | **AGPL-3.0** (dual: AGPL OR Artifex commercial) | **CONDITIONAL — see below** |

Everything except PyMuPDF is a permissive or standard copyleft license that allows
unmodified redistribution with attribution/license text.

## The decisive issue: PyMuPDF is AGPL-3.0

PyMuPDF's open-source option is AGPL-3.0. Distributing the bundled application
that includes PyMuPDF triggers AGPL obligations on the combined work:
- The entire distributed application + its Corresponding Source must be offered
  under AGPL-3.0.
- The AGPL anti-restriction clause (s.7) means NO further restriction may be
  imposed — e.g. you cannot combine AGPL software with a "no commercial use"
  condition and call that distribution compliant.
- Therefore a standalone "no commercial use" license for the whole bundle is
  INCOMPATIBLE with AGPL-3.0, because AGPL affirmatively permits commercial use.

## Unresolved tension

Standing user requirement (verbatim): **"ok for distribution, but no for comercial
use."** RC1 documentation selected AGPL-3.0, which permits commercial use. These
cannot both be satisfied at the code level while PyMuPDF is bundled under AGPL.

## Options

1. **AGPL-3.0 for the whole app, permit commercial use (RC1's choice).**
   Compliant with PyMuPDF and all bundled components. Abandons the "no commercial
   use" requirement. Requires full Corresponding Source + build recipe offer.
2. **Replace PyMuPDF with a permissive PDF library** (e.g. pypdf/pdfminer +
   another renderer) so the app is NOT forced to AGPL. Then a true source
   license with "no commercial use" is legally cleaner across the whole app.
   Cost: re-implement PDF text extraction / rendering / redaction; verify OCR
   path still works; larger change.
3. **Keep PyMuPDF but license the app under a "source-available, no-commercial"
   license.** Legally problematic: AGPL s.7 forbids adding restrictions, but a
   separate EULA covering only YOUR code (not PyMuPDF) is a grey area. Not a
   clean recommendation without legal review.
4. Pay Artifex for a **commercial PyMuPDF license** — removes the AGPL force,
   allowing your own "no-commercial" terms on your code. Cost + Artifex terms apply.

## Not yet resolved / separate
- Vendored MSVC runtime DLLs (numpy.libs/sentencepiece.libs msvcp140-*, vcomp140-*,
  and interpreter vcruntime140*) — redistribution rights are governed by Microsoft
  Redistributable License Terms, not visible in the wheel. Requires the central
  VC Redistributable path or Microsoft's permissive redistribution terms.
- Exact license texts must be assembled into a NOTICE/THIRD_PARTY_LICENSES bundle
  for the shipped artifact.
- This is an analysis, not legal advice.