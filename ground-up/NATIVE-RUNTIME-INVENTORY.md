# Native runtime inventory — ground-up (CPython 3.11.9, uv venv)

Date: 2026-12-25
Interpreter: C:/Users/User/AppData/Roaming/uv/python/cpython-3.11.9-windows-x86_64-none
Venv: C:/Users/User/cirrusredact-main/ground-up/venv (installed from requirements.lock)
Tool: CVTool dumpbin.exe /IMPORTS (14.44.35207 Hostx64)

## Scope
All 126 native files (`*.pyd`, `*.dll`) under the venv `Lib/site-packages`,
plus the interpreter directory's DLLs. Every `IMAGE_IMPORT_DESCRIPTOR` DLL was
classified as central-resolvable, vendored-in-wheel, or interpreter-local.

## Result: fully self-contained

**Every imported DLL resolves** to one of:
- Windows System32 / UCRT / API-set (`kernel32.dll`, `api-ms-win-crt-*.dll`,
  `msvcp140.dll`, `vcruntime140.dll`, etc.) — central, present on the OS.
- A hash-renamed runtime **vendored inside the official wheel**:
  - `numpy.libs/msvcp140-a4c2229bdc2a2a630acdc095b4d86008.dll` (575,056 B)
  - `sentencepiece.libs/msvcp140-a4c2229bdc2a2a630acdc095b4d86008.dll`
  - `sentencepiece.libs/vcomp140-f96f3a14d88d8846f31f3ab38a490304.dll` (213,072 B)
  - `numpy.libs/libscipy_openblas64_-63c857e738469261263c764a36be9436.dll`
- The interpreter directory's own app-local `vcruntime140.dll`,
  `vcruntime140_1.dll` (CPython ships these itself).

Unresolved imports: **0**. No import points at a DLL that is absent locally and
not a central Windows component.

## Architectural conclusion (candidate A scope)

This resolves the prior "central runtime infeasibility" hypothesis empirically.
The delvewheel-processed numpy/sentencepiece wheels are **self-contained**: their
`.pyd` files import hash-renamed runtimes that ship beside them in `.libs`, NOT a
generic central `msvcp140.dll`. Therefore:

- No central MSVC redistributable is required to satisfy these imports, because
  the hash-renamed names cannot be satisfied centrally anyway — the wheel is the
  runtime provider for its own private DLLs.
- The interpreter itself ships its `vcruntime140*.dll` application-local.
- A declarative bundle (official CPython runtime + official wheel contents,
  preserved as-is, no binary rewriting) is therefore **self-contained** with
  respect to the documented dependency set.

## Caveats / what this does NOT claim
- It does not prove the app **functions** unpacked this way (runtime data files,
  dynamic imports, model/OCR paths, DLL search order at launch must be tested by a
  real probe G3A). The inventory only proves import resolution.
- It does not cover torch/transformers native deps beyond what `onnxruntime.dll`
  shows (central-resolvable) — the full-launch resolution depends on torch DLLs
  present in the tree, verified self-contained above.
- Redistribution/legal status of vendored MSVC runtime DLLs is a separate gate,
  not answered by technical resolution.
- The exact `.libs` hash-renamed names must be re-derived reproducibly from the
  pinned wheels at install time; they are wheel contents, not code we write.