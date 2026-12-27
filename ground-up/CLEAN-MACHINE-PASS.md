# Clean-machine pass (simulated isolated environment)

Date: 2026-12-27
Bundle: C:/Users/User/cirrusredact-package/dist
Result: **PASS after fixing a real OCR-DLL-closure bug**

## What "clean machine" means here
No separate VM exists on this host (no Hyper-V access, no VirtualBox/qemu; WSL is
Linux and cannot run this Windows app). A true isolated-machine test was simulated
by actively removing every ambient dev asset and proving the bundle depends only
on its own files:
- renamed the dev `~/.cache/huggingface` (HF model cache) and the system
  `Tesseract-OCR` dir away so they CANNOT satisfy the bundle,
- set an empty temp HOME/USERPROFILE so default HF cache paths don't exist,
- stripped all `PYTHON*` env,
- limited PATH to `System32` + the bundle's `tesseract-bin`.

## Defect found and fixed (the point of the test)
OCR failed in isolation: `pytesseract TesseractError: (3221225781)` =
`0xC0000135 STATUS_DLL_NOT_FOUND`. On the dev machine this was masked because the
system Tesseract dir (with all its DLLs) was on PATH. Root cause: the build
recipe's tesseract DLL closure was broken twice —
1. an inverted filter `if ".dll" in tok: continue` skipped EVERY DLL, so the
   bundle shipped only `tesseract.exe` + traineddata;
2. the DLL-name regex `[A-Za-z0-9._-]` omitted `+`, so `libstdc++-6.dll`
   (required by tesseract and libtesseract) was never matched even after the
   first fix.
Fixed by using `dumpbin /DEPENDENTS` (includes delay-load deps), matching
`[A-Za-z0-9._+-]+\.dll`, and skipping OS DLLs. The bundle tesseract-bin now has
~30 files (26 DLLs + exe + 3 traineddata), verified: `tesseract --version` runs
with PATH=System32+bundle only; all 26 DLL closures resolve locally or to System32.

## Verified under isolation
- bundle python boot, all core imports resolve,
- GLiNER2 model loads from the BUNDLE cache (dev HF cache absent),
- `POST /redact/text` -> correct redaction,
- `POST /analyze/pdf` (image-only scanned PDF) -> OCR works, HTTP 200, PERSON/
  PHONE/EMAIL detected, via the bundle's own tesseract.

## Post-test
Dev assets restored (HF cache + system Tesseract moved back). No dev state was
left modified. Local test scripts: cleanmachine_server.py / verify*.py live under
`cirrusredact-package/`.

## Boundaries
- This is a simulated clean environment on the dev host, not a genuinely separate
  machine/image. A real clean VM/Win10 clean-machine run and a second independent
  build remain outstanding gates.
- The MSIX install (earlier) is a stronger isolation proof in some respects:
  it ran the package from the read-only WindowsApps store location.