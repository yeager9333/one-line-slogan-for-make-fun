#!/usr/bin/env python3
"""Publish the make.fun slogan entry.

Reads the single-line slogan from entry.txt beside this script and writes
it out as entry.txt under the directory named by MAKEFUN_OUTPUT_DIR.

Guards:
  * the source must be plain UTF-8 text (no NUL bytes, decodes cleanly);
  * the source must be at most 1 MiB;
  * the written copy is read back and compared byte for byte — any
    mismatch aborts loudly instead of silently shipping a wrong file.
"""

import os
import sys
from pathlib import Path

MAX_BYTES = 1_048_576
SOURCE_NAME = "entry.txt"


def fail(message: str) -> "SystemExit":
    """Print an error to stderr and exit non-zero."""
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(1)


def load_slogan(source: Path) -> bytes:
    """Read and validate the slogan file, returning its raw bytes."""
    if not source.is_file():
        fail(f"slogan file not found: {source}")
    data = source.read_bytes()
    if len(data) > MAX_BYTES:
        fail(f"slogan file is {len(data)} bytes, over the 1 MiB limit")
    if b"\x00" in data:
        fail("slogan file is not plain text (contains NUL bytes)")
    try:
        data.decode("utf-8")
    except UnicodeDecodeError:
        fail("slogan file is not valid UTF-8 text")
    return data


def publish(data: bytes, out_dir: Path) -> Path:
    """Write the slogan bytes to out_dir/entry.txt, world-readable."""
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / SOURCE_NAME
    target.write_bytes(data)
    target.chmod(0o644)
    return target


def main() -> int:
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        fail("MAKEFUN_OUTPUT_DIR is not set")
    source = Path(__file__).resolve().parent / SOURCE_NAME
    slogan = load_slogan(source)
    target = publish(slogan, Path(out_dir))
    written = target.read_bytes()
    if written != slogan:
        fail(f"verification failed: {target} differs from {source}")
    print(f"wrote {target} ({len(written)} bytes, byte-identical)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
