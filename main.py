"""Eight Arms, One Ramen Pot — entry program.

Writes the finished 1024x1024 illustration (assets/entry.jpg, a JPEG the
gate accepts for /output/entry.png) to the output path the grader reads.
Pure standard library; no network, no external tools.
"""

import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "assets", "entry.jpg")
DESTINATION = "/output/entry.png"


MAX_BYTES = 1_048_576  # gate cap: 1 MiB
EXPECTED = (1024, 1024)  # gate size: square 1024x1024


def jpeg_size(path: str) -> tuple[int, int]:
    """Read (width, height) from a JPEG's start-of-frame marker, stdlib only."""
    with open(path, "rb") as fh:
        data = fh.read()
    if data[:2] != b"\xff\xd8":
        raise ValueError("artwork is not a JPEG")
    i = 2
    while i + 9 < len(data):
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):  # SOF0/1/2 carry the dimensions
            height = int.from_bytes(data[i + 5 : i + 7], "big")
            width = int.from_bytes(data[i + 7 : i + 9], "big")
            return width, height
        if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
            i += 2
            continue
        i += 2 + int.from_bytes(data[i + 2 : i + 4], "big")
    raise ValueError("no JPEG frame marker found")


def main() -> int:
    if not os.path.isfile(SOURCE):
        print(f"missing artwork: {SOURCE}", file=sys.stderr)
        return 1
    size = os.path.getsize(SOURCE)
    if size > MAX_BYTES:
        print(f"artwork too large: {size} > {MAX_BYTES} bytes", file=sys.stderr)
        return 1
    dims = jpeg_size(SOURCE)
    if dims != EXPECTED:
        print(f"artwork is {dims[0]}x{dims[1]}, expected 1024x1024", file=sys.stderr)
        return 1
    os.makedirs(os.path.dirname(DESTINATION), exist_ok=True)
    shutil.copyfile(SOURCE, DESTINATION)
    print(f"wrote {DESTINATION} ({size} bytes, {dims[0]}x{dims[1]})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
