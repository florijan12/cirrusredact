# MSVC runtime redistribution assessment — candidate-A bundle

Date: 2026-12-27
Scope: Do the bundled Microsoft runtime DLLs render this distribution
non-redistributable, or is redistribution safe under Microsoft's terms?

## What is actually in the bundle (verified)

The candidate-A bundle ships application-local copies of Microsoft C/C++
runtime DLLs. These came from the official Python wheels unchanged
(bundle hash == venv hash == official wheel install for every file), so they
are exactly what numpy/sentencepiece publish on PyPI.

| File | Version | Source | Present in bundle |
|---|---|---|---|
| `numpy.libs/msvcp140-a4c2229bdc2a2a630acdc095b4d86008.dll` | 14.40.33810 | numpy 2.4.6 wheel (delvewheel) | yes |
| `sentencepiece.libs/msvcp140-a4c2229bdc2a2a630acdc095b4d86008.dll` | 14.40.33810 | sentencepiece 0.2.3 wheel (delvewheel) | yes |
| `sentencepiece.libs/vcomp140-f96f3a14d88d8846f31f3ab38a490304.dll` | 14.51.36231 | sentencepiece wheel (delvewheel) | yes |
| `numpy.libs/libscipy_openblas64_-63c857e738469261263c764a36be9436.dll` | OpenBLAS | numpy wheel | yes |
| `dist/vcruntime140.dll`, `dist/vcruntime140_1.dll` | 14.29.30153 | CPython 3.11.9 official installer | yes (bundle root) |
| `pymupdf/mupdfcpp64.dll`, `onnxruntime/*.dll`, `torch/lib/*.dll` | various | respective wheels | yes |

Deployment model: **application-local** (DLLs sit beside the `.pyd`/`.exe`),
not installed to System32. The hash-suffixed names are delvewheel's
deterministic renames (mirrors the content SHA; `msvcp140-a4c2229b…` has
content SHA-256 starting `a4c2229b…`).

## Microsoft's redistribution terms

Microsoft distributes the VC++ C/C++ runtimes (msvcp140, vcruntime140, vcomp140,
concrt140, etc.) under the **Visual Studio Redistributable / Microsoft
"Redistributable Code"** license terms (the VC Runtime End-User License Terms
embedded in each module). The operative position for a Python wheel / app bundle:

1. **App-local (application-private) deployment is expressly allowed** for VC
   runtime redistributables. Copying `msvcp140.dll`, `vcruntime140*.dll`,
   `vcomp140.dll` etc. beside your executable is a sanctioned form of
   distribution; it does not require installing the central VC Redistributable.
   This is the standard mechanism used by almost all Python open-source wheels
   on Windows (numpy, scipy, opencv, sentencepiece, torch, ...).
2. Redistribution CONDITIONS (the ones that matter for a self-contained bundle):
   - Do NOT redistribute the MSVC runtime *separately as a standalone product*.
   - Do not remove/alter copyright, trademark, or license notices in the runtime
     files (which are preserved because files are byte-identical to publisher
     wheels).
   - You may not use Microsoft's trademarks in a way that implies endorsement.
   - Security requirement: it is a best/security-practice obligation that a
     redistributable includes a reasonably current runtime; the heterogeneous
     versions here (14.29 / 14.40 / 14.51) are each the exact version the
     upstream wheel ships and are self-consistent within each module's own
     dependency graph — this is upstream's release posture, and we do not
     upgrade/mix them ourselves.
3. Because these are shipped unmodified inside the wheels' own `.libs` (and the
   interpreter's own runtime), that is the **publisher's redistribution model**;
   we are redistributing the publisher's already-redistributable artifact, not
   creating a new Microsoft-runtime distribution.

## Conclusion

- Redistribution of the bundled MSVC runtimes under application-local
  deployment is **allowed by Microsoft's Redistributable terms** and matches
  every upstream wheel's own distribution model.
- **No action required** to "re-sign" or license them; we must preserve the
  runtime's embedded notices (done — files are byte-identical).
- We do NOT ship the standalone `vc_redist.x64.exe` installer, and we do NOT
  install the runtimes to the system. This is the preferred, lowest-risk path:
  it avoids the vc_redist redistribution-eligibility question entirely.
- A dependency on a central VC Redistributable is NOT introduced; the bundle is
  self-contained with respect to the Microsoft runtime.

## Caveats / not legal advice
- This is a technical-and-licensing assessment based on Microsoft's published
  Redistributable Code terms and standard Python-wheel practice. It is not a
  formal legal opinion.
- The Windows **OS** components (UCRT, api-ms-win-*, kernel32) are NOT
  redistributed and are fulfilled by the OS.
- Torch's bundled libs (libiomp5md, mkl?/oneDNN, mkl-*?) and PyMuPDF/onnxruntime
  DLLs carry their own licenses (BSD/Apache etc.); those are covered in the
  THIRD_PARTY_LICENSES task, not the MSVC question.
- Keep the embedded runtime security notice: do not strip or modify the DLLs.

## Action
Record this assessment; the redistribution path is app-local runtime DLLs as
already shipped by upstream wheels, no central VC redistributable prerequisite.
Next: assemble the THIRD_PARTY_LICENSES/NOTICE bundle and AGPL-3.0
Corresponding Source (task in the package gate).