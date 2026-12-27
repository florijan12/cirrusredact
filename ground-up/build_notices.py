"""Assemble the THIRD_PARTY_LICENSES directory + THIRD_PARTY_NOTICES index.

Reads the collected per-package license texts and writes:
  <bundledir>/LICENSES/THIRD_PARTY_NOTICES.txt   (human-readable index)
  <bundledir>/LICENSES/<package>_<file>          (each unique text)
plus a NOTICE pointing at the AGPL LICENSE and the source offer.

Assumes ground-up/collect_licenses.py already copied texts into
cirrusredact-package/third-party-licenses and that LICENSE (AGPL-3.0) exists at
the repo root.
"""
import json, os, shutil, re
from pathlib import Path

SRC = Path(r"C:/Users/User/cirrusredact-package/third-party-licenses")
REPO = Path(r"C:/Users/User/cirrusredact-main")
DEST = Path(r"C:/Users/User/cirrusredact-package/dist/_internal/LICENSES")

DEST.mkdir(parents=True, exist_ok=True)

manifest = json.loads((SRC / "_LICENSE-MANIFEST.json").read_text())

# copy each unique text into LICENSES/
copied = []
for m in manifest:
    if "copy" in m:
        shutil.copy2(SRC / m["copy"], DEST / m["copy"])
        copied.append(m["copy"])

# Build the package->licence summary table from dist-info METADATA + filenames
def pkg_name(mpath):
    # mpath like 'torch-2.15.0+cpu.dist-info/licenses/third_party/.../LICENSE'
    first = mpath.split("/")[0]
    if ".dist-info" in first:
        base = first[:first.index(".dist-info")]
    elif first.endswith(("_LICENSE", "_licences")):
        base = first
    else:
        base = first
    return base

pkgs = {}
for m in manifest:
    nm = pkg_name(m["path"])
    fname = m["path"].split("/")[-1]
    pkgs.setdefault(nm, []).append(fname)

# Offline-fetched license texts for components whose wheels ship no LICENSE and
# which the wheel-derived manifest therefore misses. Kept here so regeneration is
# complete. Files must already exist under DEST (added by build_extra_licenses or
# a prior manual step); if missing they are skipped with a warning.
EXTRA_LICENSES = {
    "presidio-analyzer-2.2.366": ["presidio_analyzer-anonymizer_MIT.txt"],
    "presidio-anonymizer-2.2.366": ["presidio_analyzer-anonymizer_MIT.txt"],
    "sentencepiece-0.2.3": ["sentencepiece_APACHE-2.0.txt"],
    "tokenizers-0.22.2": ["tokenizers_APACHE-2.0.txt"],
    "proxy_tools-0.1.0": ["proxy_tools_MIT.txt"],
    "pymupdf4llm-2.3": ["pymupdf4llm_layout_AGPL-3.0.txt"],
    "pymupdf_layout-2.3": ["pymupdf4llm_layout_AGPL-3.0.txt"],
}
for nm, files in EXTRA_LICENSES.items():
    for f in files:
        if (DEST / f).exists():
            pkgs.setdefault(nm, []).append(f)
        else:
            print(f"WARN: extra license file missing: {f}")

lines = []
lines.append("Cirrus Redact - THIRD-PARTY NOTICES")
lines.append("====================================")
lines.append("")
lines.append("This application is licensed to you under the GNU Affero General")
lines.append("Public License version 3 (AGPL-3.0). That license text is in the")
lines.append("LICENSE file included with the package and/or in the accompanying")
lines.append("corresponding source. This notice lists the separately-licensed")
lines.append("third-party components shipped with the application and where their")
lines.append("license texts are archived.")
lines.append("")
lines.append("Complete corresponding source and the build recipe for this release")
lines.append("are offered under the terms of the AGPL-3.0, Section 6(d); see the")
lines.append("included SOURCE_OFFER.txt for the location.")
lines.append("")
lines.append("Components and license texts in this folder:")
lines.append("")
for nm in sorted(pkgs):
    lines.append(f"  {nm}")
    for f in sorted(set(pkgs[nm])):
        lines.append(f"      {f}")
lines.append("")
lines.append("Individual license texts are reproduced verbatim in this folder.")
lines.append("")

idx = DEST / "THIRD_PARTY_NOTICES.txt"
idx.write_text("\n".join(lines), encoding="utf-8")

notice = DEST / "NOTICE"
notice.write_text(
    "Cirrus Redact\n"
    "Copyright (C) 2026\n"
    "Licensed under the GNU Affero General Public License, version 3\n"
    "(see the LICENSE file at the repository root).\n\n"
    "This product includes software developed by many third parties, each of\n"
    "which is distributed under its own license. See THIRD_PARTY_NOTICES.txt\n"
    "and the license texts archived alongside it.\n\n"
    "This product includes PyMuPDF (AGPL-3.0 / Artifex commercial; the AGPL\n"
    "option applies), its MuPDF core, and the Tesseract OCR engine.\n",
    encoding="utf-8")

source_offer = DEST / "SOURCE_OFFER.txt"
source_offer.write_text(
    "Cirrus Redact - Corresponding Source Offer\n"
    "==============================================\n\n"
    "In accordance with the GNU Affero General Public License, version 3, and in\n"
    "particular Section 6(d), this distribution makes the complete corresponding\n"
    "source code available at no charge.\n\n"
    "Source location: https://github.com/florijan12/cirrusredact\n\n"
    "Build recipe and dependency lock: see the ground-up/ directory in that\n"
    "repository (build_candidate_a.py, requirements.lock, RESOLUTION-PROVENANCE.md).\n\n"
    "Written offers for corresponding source are valid for as long as offers for\n"
    "the object code are made (AGPL-3.0 Section 6(b)).\n",
    encoding="utf-8")

total = sum(1 for _ in DEST.iterdir())
print(f"assembled {total} files under {DEST}")
print("index:", len(lines), "lines")
# quick sanity: list all copied license files
for f in sorted(DEST.iterdir()):
    print("  ", f.name)