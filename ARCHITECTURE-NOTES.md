# Cirrus Redact — ground-up architecture (from fresh main clone)

Commit: `745e4448ca26bdd3acab7107625ebbe5b048d8b1`
Working tree: `C:/Users/User/cirrusredact-main`

This is a clean restart anchored to the published application source. It supersedes the
rejected candidate infrastructure. No build, commit, push, deploy, licensing approval, or
publication approval exists for anything below.

## Application shape (from source)

- `app.py` — FastAPI backend (analysis + redaction/pseudonymization). Imports PyMuPDF
  (`fitz`), Pillow, pytesseract, spaCy, Presidio analyzer/anonymizer, GLiNER2, FastAPI,
  Pydantic, uvicorn.
- `windows-build/launcher_local.py` — local launcher: sets `HF_HOME`, offline flags,
  Tesseract `PATH`, then runs uvicorn on loopback and opens the UI.
- `static/` — browser UI.
- `worker.js` / `wrangler.jsonc` — Cloudflare Worker for the download/source routes.
- Model: `martinkorelic/rudar-gliner2-sl-pii` at revision
  `ad9a7e7d5c5295b2390b36a4d6f8a4c3d2af41d6`.
- OCR: Tesseract + Slovenian language data; PyMuPDF for PDF.

## Dependency baseline (authoritative source = Dockerfile + import graph)

`requirements.txt` (4 entries) is stale and does not match the app. Dockerfile lists
direct dependencies but NO exact versions except `gliner2==2.0.0` and
`transformers>=4.57,<5`:

torch, gliner2==2.0.0, peft, transformers>=4.57,<5, sentencepiece, protobuf,
presidio-analyzer, presidio-anonymizer, spacy, pymupdf, pytesseract, pillow,
fastapi, uvicorn, python-multipart, tesseract-ocr, tesseract-ocr-slv

### Ground-up tasks
1. Pin every direct dependency to an exact, publisher-anchored artifact (SHA-256) on
   Windows CPython 3.11.9 x64. `gliner2==2.0.0` and the transformers range must become
   exact immutable versions.
2. Resolve the complete transitive lock from the import graph (not from stale
   requirements), then verify each pinned artifact against the publisher.
3. Enumerate native/runtime imports of every `.pyd`/`.dll` in the pinned wheels and the
   interpreter directory; classify as central-resolvable, hash-renamed/private, or
   interpreter-local `vcruntime140*.dll`. A hashed/private runtime is a stop-and-escalate
   under a separate redistribution decision, never silenced by binary rewriting.
4. Decide packaging architecture AFTER the inventory (declarative official-runtime
   bundle vs. sandboxed PyInstaller), not before — the previous failure was starting from
   PyInstaller assumptions.

## Known constraints / lessons carried forward

- PyInstaller Analysis/hooks execute third-party code during build; isolated children
  inherit the parent env + augmented PYTHONPATH. Hash verification proves origin, not
  behavior. No packaging decision may assume otherwise.
- No self-generated manifest may serve as independent provenance; anchors must come from
  the publisher and be reviewed before the tree is created.
- Validation must be bound to actual consumption (handles/immutable snapshot), not
  check-then-open; Win32 identity must include ADS, reparse points, hardlinks, 8.3 names,
  and strict schema types.
- No in-place import-table rewriting of official wheels.
- Licensing of redistribution, native provenance, Corresponding Source, clean-machine
  matrix, and second-build reproducibility remain separate gates.

## Current external constraint

Subagent design review is blocked (provider billing HTTP 402) until the provider/model is
switched or credits added. Design review is therefore paused but not abandoned.

## Immediate next step (gated on not starting a build)

Pin the real transitive dependency set to exact publisher artifacts and record a verified
input lock in this tree. Only after inventory and packaging-architecture decision (plus a
review once billing is restored) does a build begin.
