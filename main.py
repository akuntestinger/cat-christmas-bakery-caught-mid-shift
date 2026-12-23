#!/usr/bin/env python3
"""Caught Mid-Shift: The Cat Who Ran Christmas.

Renders the original 1024x1024 JPEG artwork to the make.fun output path.
Standard library only.
"""
import base64
import os
import sys
from pathlib import Path

MAX_BYTES = 1048576


def main() -> int:
    here = Path(__file__).resolve().parent
    data_file = here / "image_data.txt"
    encoded = "".join(data_file.read_text(encoding="utf-8").split())
    image = base64.b85decode(encoded.encode("ascii"))

    if len(image) > MAX_BYTES:
        print(f"image too large: {len(image)} bytes", file=sys.stderr)
        return 1
    if not (image[:3] == b"\xff\xd8\xff" and image[-2:] == b"\xff\xd9"):
        print("image data is not a complete JPEG", file=sys.stderr)
        return 1

    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / "entry.png"
    output_path.write_bytes(image)
    os.chmod(output_path, 0o644)
    print(f"wrote {output_path} ({len(image)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
