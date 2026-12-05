"""news-image-20261204 entry program.

Reads image.b64 beside this script, decodes it, verifies the PNG
signature, and writes the bytes to the output location the harness
expects: OUTPUT_PATH if set, else MAKEFUN_OUTPUT_DIR/entry.png,
else /output/entry.png. Standard library only, deterministic.
The base64 payload is stored as one unwrapped line in image.b64.
"""

import base64
import binascii
import os
import sys

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
B64_NAME = "image.b64"


def output_destination() -> str:
    """Resolve where the decoded PNG should be written."""
    explicit = os.environ.get("OUTPUT_PATH")
    if explicit:
        return explicit
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if out_dir:
        return os.path.join(out_dir, "entry.png")
    return "/output/entry.png"


def read_png_bytes(base_dir: str) -> bytes:
    """Load and validate the base64-encoded PNG stored next to us."""
    source = os.path.join(base_dir, B64_NAME)
    with open(source, "rb") as reader:
        payload = reader.read().strip()
    if not payload:
        raise SystemExit(f"error: {source} holds no data")
    try:
        raw = base64.b64decode(payload, validate=True)
    except (binascii.Error, ValueError) as problem:
        raise SystemExit(f"error: {B64_NAME} failed base64 decoding: {problem}")
    if not raw.startswith(PNG_MAGIC):
        raise SystemExit("error: decoded payload is not a PNG image")
    return raw


def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    png = read_png_bytes(here)
    destination = output_destination()
    os.makedirs(os.path.dirname(os.path.abspath(destination)), exist_ok=True)
    staging = destination + ".part"
    with open(staging, "wb") as writer:
        writer.write(png)
    os.replace(staging, destination)
    print(f"wrote {len(png)} PNG bytes to {destination}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
