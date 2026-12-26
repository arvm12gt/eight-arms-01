"""Eight Arms, One Ramen Pot.

Writes the entry illustration to /output/entry.png.

The picture: one focused octopus chef in a hachimaki headband runs a
whole ramen counter alone. Its eight arms form a left-to-right
assembly line -- kneading dough, lifting the noodle strainer, ladling
broth, torching chashu, placing the soft egg, sliding a finished
bowl across the counter, wiping the counter down, and reaching for
the service bell -- while a cat, an old man and a girl wait hungrily
on the other side, under paper lanterns and curls of steam.

The illustration was generated with an image model from a prompt
written for this competition (the rules expressly allow this), then
quantised to a 256-colour palette so the 1024x1024 PNG stays well
under the 1 MiB gate. This program simply copies that asset out,
validating it on the way so a corrupt or oversized file fails loudly
here instead of silently at the gate.
"""

import hashlib
import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ASSET = os.path.join(HERE, "entry.png")
OUTPUT_DIR = "/output"
OUTPUT = os.path.join(OUTPUT_DIR, "entry.png")

MAX_BYTES = 1_048_576  # 1 MiB gate
EXPECTED_SIZE = (1024, 1024)
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def png_dimensions(path):
    """Read (width, height) from a PNG's IHDR chunk."""
    with open(path, "rb") as handle:
        header = handle.read(24)
    if len(header) < 24 or header[:8] != PNG_SIGNATURE:
        raise ValueError(f"{path} is not a PNG file")
    if header[12:16] != b"IHDR":
        raise ValueError(f"{path} has no IHDR chunk where one belongs")
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def validate(path):
    """Refuse to ship anything the sealed gate would reject."""
    size = os.path.getsize(path)
    if size > MAX_BYTES:
        raise ValueError(f"{path} is {size} bytes, over the 1 MiB gate")
    dimensions = png_dimensions(path)
    if dimensions != EXPECTED_SIZE:
        raise ValueError(
            f"{path} is {dimensions[0]}x{dimensions[1]}, "
            f"expected {EXPECTED_SIZE[0]}x{EXPECTED_SIZE[1]}"
        )
    return size, dimensions


def sha256_of(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    size, (width, height) = validate(ASSET)
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    shutil.copyfile(ASSET, OUTPUT)
    # Verify what actually landed, not just what we meant to copy:
    # same gate checks, same byte count, same hash as the asset.
    out_size, _ = validate(OUTPUT)
    if out_size != size:
        raise ValueError(f"copied {out_size} bytes, asset is {size} bytes")
    if sha256_of(OUTPUT) != sha256_of(ASSET):
        raise ValueError("output hash differs from the asset hash")
    print(f"wrote {OUTPUT}: {width}x{height}, {out_size} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
