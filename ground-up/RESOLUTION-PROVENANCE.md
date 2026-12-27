# Ground-up dependency resolution — provenance record

Date: 2026-12-25
Interpreter: CPython 3.11.9 (AMD64), installed via `uv python install 3.11.9`
  Path: C:/Users/User/AppData/Roaming/uv/python/cpython-3.11.9-windows-x86_64-none/python.exe
Resolver: uv 0.14.0 `uv pip compile --generate-hashes`

## Inputs (requirements.in)
Derived from Dockerfile direct dependencies, with constraints applied:
- gliner2==2.0.0  (Dockerfile pin)
- transformers>=4.57,<5  (Dockerfile range)
- torch==2.16.0+cpu  (added explicitly: CPU wheel required; plain torch==2.16.0 would resolve the wrong 132MB PyPI build)

## Indexes
- Primary: https://download.pytorch.org/whl/cpu   (torch CPU wheels)
- Extra:   https://pypi.org/simple
- `--index-strategy unsafe-best-match` required because uv's default only
  considers the first index that contains a package; both indexes are the
  official publishers. This is a documented, deliberate choice.

## Output
- requirements.lock: 85 packages, exact versions, `--hash=sha256:` for every
  artifact (1791 hash lines), pip-compatible.
- Verified: torch==2.16.0+cpu (CPU wheel, not the PyPI general build);
  numpy==2.4.6; all 85 direct+transitive packages present.

## Cross-check note
The checked-in `requirements.txt` (4 packages) is stale and does not match the
app import graph. This lock is derived from the Dockerfile set + imports and
supersedes it for build purposes. The lock is a resolution artifact; it is NOT
itself independent provenance. Each hash must be cross-checked against the
publisher's published value before install, and the resolved wheels inspected
for native/runtime imports (central vs hash-renamed/private) before any build
decision.

## Hash verification (DONE 2026-12-25)
- 84 PyPI-published packages: every `--hash=sha256:` line in the lock matched
  the SHA-256 published in PyPI's own JSON metadata. No mismatch.
- torch==2.16.0+cpu: all 29 lock hashes match the SHA-256 values published on
  the official pytorch CPU index (`download.pytorch.org/whl/cpu/torch/`). The
  actual `torch-2.16.0+cpu-cp311-cp311-win_amd64.whl` (132,022,918 bytes) was
  downloaded; its SHA-256 `c4cfa1127380c6e59b2c8afdd699f80d6c7007c9187aab2fcaa9a8f5cc9d3b8a`
  matches both the publisher page and the lock.
- Net result: the requirement lock is provenance for EXACT immutable artifacts
  anchored to publisher-published values, not a self-derived manifest.

## Still to do (must not be skipped)
- Enumerate .pyd/.dll runtime imports in every pinned wheel + interpreter dir;
  classify central-resolvable / hash-renamed/private / interpreter-local.
- Decide packaging architecture (declarative official-runtime bundle vs
  sandboxed PyInstaller) AFTER that inventory.
- Independent design/review gate once provider billing is restored.
