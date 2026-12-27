"""Regenerate FILE-MANIFEST.sha256.txt for a Cirrus Redact bundle root.

Format (matches the original): one line per file
    <sha256>  <size-bytes>  <relpath-with-backslashes>
Walk order is os.walk topdown (disk order), matching the original. The manifest
file itself is excluded (self-reference). MSVC redistributable DLLs and every
other file are included.

Usage: python generate_manifest.py <bundle-root>
"""
import os, hashlib, sys
from pathlib import Path

def main(root):
    root = os.path.abspath(root)
    out_path = os.path.join(root, "FILE-MANIFEST.sha256.txt")
    tmp = out_path + ".tmp"
    n = 0
    with open(tmp, "w", encoding="utf-8", newline="\n") as fh:
        for dirpath, _dirs, files in os.walk(root):
            for fn in sorted(files, key=str.lower):
                full = os.path.join(dirpath, fn)
                rel = os.path.relpath(full, root).replace("/", "\\")
                if rel == "FILE-MANIFEST.sha256.txt" or rel == "FILE-MANIFEST.sha256.txt.tmp":
                    continue
                with open(full, "rb") as f:
                    h = hashlib.sha256()
                    for chunk in iter(lambda: f.read(1 << 20), b""):
                        h.update(chunk)
                size = os.path.getsize(full)
                fh.write("%s  %d  %s\n" % (h.hexdigest(), size, rel))
                n += 1
    os.replace(tmp, out_path)
    print("wrote %s with %d entries" % (out_path, n))

if __name__ == "__main__":
    main(sys.argv[1])