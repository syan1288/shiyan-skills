#!/usr/bin/env python3
"""Check poster file properties without modifying or uploading the image."""

from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image

FORMAT_BY_SUFFIX = {".png": "PNG", ".jpg": "JPEG", ".jpeg": "JPEG", ".webp": "WEBP"}


def validate(path: Path, width: int, height: int, max_bytes: int) -> tuple[int, int]:
    if path.is_symlink():
        raise ValueError("poster must not be a symbolic link")
    expected_format = FORMAT_BY_SUFFIX.get(path.suffix.lower())
    if expected_format is None:
        raise ValueError("poster must be PNG, JPEG, or WebP")
    with Image.open(path) as image:
        if image.format != expected_format:
            raise ValueError("file contents must match the filename format")
        if image.size != (width, height):
            raise ValueError(f"poster must be exactly {width} x {height} pixels")
    if path.stat().st_size >= max_bytes:
        raise ValueError(f"poster must be smaller than {max_bytes} bytes")
    return (width, height)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("poster", type=Path)
    parser.add_argument("--width", type=int, default=1080)
    parser.add_argument("--height", type=int, default=1920)
    parser.add_argument("--max-bytes", type=int, default=5 * 1024 * 1024)
    args = parser.parse_args()
    if args.width <= 0 or args.height <= 0 or args.max_bytes <= 0:
        parser.error("width, height, and max-bytes must be positive")
    size = validate(args.poster, args.width, args.height, args.max_bytes)
    print(f"OK {args.poster}: {size[0]}x{size[1]}, {args.poster.stat().st_size} bytes")


if __name__ == "__main__":
    main()
