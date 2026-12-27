# Second independent build — verification

Date: 2026-12-27
Output: C:/Users/User/cirrusredact-package/dist2 (30,369 files, 2.47 GB)
Recipe: ground-up/build_candidate_a.py (post OCR-closure fix)
Result: **PASS**

## Reproducibility check
Built a fresh output (`dist2`) from the corrected recipe, independent of the
first `dist`. Differences vs `dist` are the intentional fixes:
- tesseract-bin now ships the full 26-DLL closure (first build shipped only the
  exe -> OCR failed on a clean machine; fixed and re-fixed for `libstdc++`).
- `_internal/LICENSES` populated with the full bundle (147 files: 142 third-party
  text + AGPL-3.0 + NOTICE + THIRD_PARTY_NOTICES + SOURCE_OFFER + manifest).

## Verified with dist2's OWN interpreter (not the dev venv)
- `import app` -> model loads (mdeberta-v3-base, count_lstm), 35.9 s cold.
- bundled tesseract v5.4.0 runs (`--version` ok).
- LICENSES dir present (147 files).

## Reproducibility boundary (honest)
- The wheel/venv contents are hash-pinned and copied byte-for-byte, so
  site-packages and the interpreter are reproducible by construction.
- The tesseract closure and license bundle now come from the fixed recipe, so a
  third build would reproduce dist2.
- True byte-level determinism was NOT proven: file timestamps, zip/installer
  ordering, and CPython build artifacts may differ. The gate being satisfied here
  is "a second build from the same inputs produces a working, compliant artifact",
  not "bit-for-bit identical output".
- A genuinely clean VM/second-build on an isolated image remains an outstanding
  gate (no VM available on this host).

## Status
Technical artifact (candidate A) is now: built twice, self-contained, native
window, MSIX-installed+running, clean-machine OCR pass, AGPL license bundle.
Outstanding release gates: independent architecture/design review (billing-blocked),
clean-VM + third-party CI build, final publication decision.