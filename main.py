#!/usr/bin/env python3
"""Entry program for news-image-20261127.

The front-page image is rendered ahead of time and ships beside this
file as entry.png. At grade time the program copies those exact bytes
to the output directory, so two runs always produce identical output
and only the Python standard library is needed.
"""

import os
import struct
import sys

SOURCE_NAME = "entry.png"
OUTPUT_NAME = "entry.png"
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1048576
MAX_SIDE = 1024


def output_directory():
    """Where the grader expects the image to land."""
    configured = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if configured:
        return configured
    return "/output"


def check_image(data):
    """Refuse anything the gate would refuse, before writing a byte."""
    if len(data) > MAX_BYTES:
        return "image is over the 1 MiB cap"
    if not data.startswith(PNG_SIGNATURE) or len(data) < 24:
        return "bundled file is not a PNG"
    width, height = struct.unpack(">II", data[16:24])
    if width > MAX_SIDE or height > MAX_SIDE:
        return "image side over 1024 pixels"
    return None


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, SOURCE_NAME)
    if not os.path.isfile(source):
        print("missing bundled image: " + source, file=sys.stderr)
        return 1
    with open(source, "rb") as fh:
        data = fh.read()
    problem = check_image(data)
    if problem:
        print(problem, file=sys.stderr)
        return 1
    target_dir = output_directory()
    os.makedirs(target_dir, exist_ok=True)
    target = os.path.join(target_dir, OUTPUT_NAME)
    # Write in one go and flush to disk so a short write can never
    # leave a truncated image behind for the gate to reject.
    with open(target, "wb") as fh:
        fh.write(data)
        fh.flush()
        os.fsync(fh.fileno())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
