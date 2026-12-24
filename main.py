#!/usr/bin/env python3
"""THE SECONDHAND MOON, No. 13 -- spare moons and moonlight refills.

The shopfront picture (600x800 portrait) is drawn programmatically by
draw.py and committed as shopfront.png; this entrypoint copies it to
/output/entry.png, exactly as the bounty kit allows.  Pure stdlib, so
it runs anywhere the grader does: python3 -P -s main.py
"""
import os
import shutil
import struct

HERE = os.path.dirname(os.path.abspath(__file__))


def png_size(path):
    """(width, height) from the PNG IHDR chunk, stdlib only."""
    with open(path, "rb") as fh:
        head = fh.read(24)
    assert head[:8] == b"\x89PNG\r\n\x1a\n", "shopfront.png is not a PNG"
    return struct.unpack(">II", head[16:24])


def main():
    src = os.path.join(HERE, "shopfront.png")
    size = png_size(src)
    assert size == (600, 800), f"expected 600x800 portrait, got {size}"
    assert os.path.getsize(src) <= 1_048_576, "image over the 1 MiB gate"
    os.makedirs("/output", exist_ok=True)
    shutil.copyfile(src, "/output/entry.png")
    print(f"wrote /output/entry.png ({size[0]}x{size[1]}, "
          f"{os.path.getsize(src)} bytes)")


if __name__ == "__main__":
    main()
