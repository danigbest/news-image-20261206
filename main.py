#!/usr/bin/env python3
"""Entry point for the News Image 6 December bounty.

Copies the pre-rendered poster (output/entry.png, produced by render.py)
into $MAKEFUN_OUTPUT_DIR/entry.png. Stdlib only, no network, deterministic.
"""

import hashlib
import os
import shutil
import sys


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(65536), b""):
            h.update(block)
    return h.hexdigest()


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "output", "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        print("MAKEFUN_OUTPUT_DIR is not set", file=sys.stderr)
        return 1
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    # Verify the copy byte-for-byte so a truncated copy never passes silently.
    if sha256(src) != sha256(dst):
        print("copy verification failed: SHA-256 mismatch", file=sys.stderr)
        return 1
    print("copied", src, "->", dst, "sha256", sha256(dst))
    return 0


if __name__ == "__main__":
    sys.exit(main())
