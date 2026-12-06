#!/usr/bin/env python3
"""Copy the pre-rendered 5 December 2026 front page to the output dir.

Standard library only: the image itself is rendered at build time by
gen.py (Pillow), so this entry point runs anywhere.
"""
import os
import shutil


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, "entry.png")
    shutil.copyfile(source, dest)
    print("wrote", dest, os.path.getsize(dest), "bytes")


if __name__ == "__main__":
    main()
