"""Caught Mid-Shift cat Christmas bakery."""

import base64
import os
import sys
from pathlib import Path

MAX_BYTES = 1048576


def fail(message):
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(1)


def main():
    here = Path(__file__).resolve().parent
    data_path = here / "image_data.txt"
    try:
        raw_text = data_path.read_text(encoding="ascii")
    except OSError as exc:
        fail(f"cannot read {data_path}: {exc}")

    compact = "".join(raw_text.split())
    if not compact:
        fail("image_data.txt is empty")

    try:
        payload = base64.b85decode(compact)
    except (ValueError, base64.binascii.Error) as exc:
        fail(f"base85 decoding failed: {exc}")

    assert len(payload) > 0, "decoded payload must not be empty"
    # Dimension-independent sanity check: a real JPEG carries at least
    # one quantisation (DQT, 0xFFDB) or start-of-frame (0xFFC0/0xFFC2)
    # marker shortly after the header, well before the image data.
    header = payload[:4096]
    if not any(marker in header for marker in (b"\xff\xdb", b"\xff\xc0", b"\xff\xc2")):
        fail("decoded data lacks a JPEG DQT/SOF marker in its header")
    if len(payload) > MAX_BYTES:
        fail(f"decoded image is {len(payload)} bytes, over the {MAX_BYTES} byte limit")
    if len(payload) < 4 or not payload.startswith(b"\xff\xd8"):
        fail("decoded data does not start with JPEG magic bytes")
    if not payload.endswith(b"\xff\xd9"):
        fail("decoded data does not end with JPEG end-of-image marker")

    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    try:
        output_dir.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        fail(f"cannot create output directory {output_dir}: {exc}")

    output_path = output_dir / "entry.png"
    try:
        output_path.write_bytes(payload)
        os.chmod(output_path, 0o644)
    except OSError as exc:
        fail(f"cannot write {output_path}: {exc}")

    print(f"wrote {output_path} ({len(payload)} bytes)")


if __name__ == "__main__":
    main()
