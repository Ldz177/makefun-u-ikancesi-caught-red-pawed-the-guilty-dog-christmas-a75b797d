#!/usr/bin/env python3
"""Caught red-pawed: write the guilty-dog Christmas picture to /output/entry.png.

The picture itself ships with this repository as entry.png (1024x1024 PNG,
under the 1 MiB gate). This program copies it to the output path the
competition harness reads. Pure standard library, no network, deterministic.

Output path defaults to /output/entry.png and can be overridden for local
testing with the OUTPUT_PATH environment variable or a single CLI argument.
"""

import os
import shutil
import sys
from pathlib import Path

DEFAULT_OUTPUT = "/output/entry.png"
ASSET_NAME = "entry.png"


def asset_path() -> Path:
    """Locate the bundled picture next to this file."""
    return Path(__file__).resolve().parent / ASSET_NAME


def output_path(argv: list[str]) -> Path:
    if len(argv) > 1:
        return Path(argv[1])
    env = os.environ.get("OUTPUT_PATH")
    if env:
        return Path(env)
    return Path(DEFAULT_OUTPUT)


MAX_BYTES = 1_048_576  # 1 MiB gate
MAX_SIDE = 1024  # pixel gate per side
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def validate_picture(path: Path) -> str | None:
    """Check the bundled picture against the competition gate.

    Returns an error message, or None when the picture is a whole PNG
    within the byte and pixel limits. Dimensions come from the IHDR
    chunk (bytes 16-24, big-endian width then height), so no image
    library is needed.
    """
    data = path.read_bytes()
    if len(data) > MAX_BYTES:
        return f"picture is {len(data)} bytes, over the {MAX_BYTES}-byte gate"
    if not data.startswith(PNG_SIGNATURE) or data[12:16] != b"IHDR":
        return "picture is not a PNG with an IHDR chunk"
    width = int.from_bytes(data[16:20], "big")
    height = int.from_bytes(data[20:24], "big")
    if width > MAX_SIDE or height > MAX_SIDE:
        return f"picture is {width}x{height}, over the {MAX_SIDE}px gate"
    print(f"validated {path.name}: PNG {width}x{height}, {len(data)} bytes")
    return None


def main(argv: list[str]) -> int:
    src = asset_path()
    if not src.is_file():
        print(f"missing bundled picture: {src}", file=sys.stderr)
        return 1
    error = validate_picture(src)
    if error:
        print(error, file=sys.stderr)
        return 1
    dest = output_path(argv)
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, dest)
    print(f"wrote {dest} ({dest.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
