"""Generate the extension icons as PNG files using only the standard library.

The icon is a rounded green square with a white "N" stroke. Edges are
anti-aliased by supersampling each pixel.

Usage:
    python scripts/generate_icons.py
"""

from __future__ import annotations

import math
import struct
import zlib
from pathlib import Path

SIZES = (16, 32, 48, 128)
OUTPUT_DIR = Path(__file__).resolve().parents[1] / "public" / "icons"

BACKGROUND = (47, 111, 94)  # #2f6f5e, same as the side panel accent
FOREGROUND = (255, 255, 255)
SUPERSAMPLE = 4

# Geometry in a unit square (0..1).
CORNER_RADIUS = 0.22
STROKE = 0.13
# The "N": left bar, diagonal, right bar.
N_SEGMENTS = (
    ((0.30, 0.74), (0.30, 0.26)),
    ((0.30, 0.26), (0.70, 0.74)),
    ((0.70, 0.74), (0.70, 0.26)),
)


def inside_rounded_square(x: float, y: float) -> bool:
    r = CORNER_RADIUS
    cx = min(max(x, r), 1 - r)
    cy = min(max(y, r), 1 - r)
    return (x - cx) ** 2 + (y - cy) ** 2 <= r * r


def distance_to_segment(px: float, py: float, a: tuple[float, float], b: tuple[float, float]) -> float:
    (ax, ay), (bx, by) = a, b
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))


def sample(x: float, y: float) -> tuple[float, float]:
    """Return (coverage of the square, coverage of the letter) for one sample point."""
    if not inside_rounded_square(x, y):
        return 0.0, 0.0
    on_letter = any(distance_to_segment(x, y, a, b) <= STROKE / 2 for a, b in N_SEGMENTS)
    return 1.0, 1.0 if on_letter else 0.0


def render(size: int) -> bytes:
    rows = []
    n = SUPERSAMPLE
    for py in range(size):
        row = bytearray([0])  # PNG filter type "None"
        for px in range(size):
            square = letter = 0.0
            for sy in range(n):
                for sx in range(n):
                    s, l = sample((px + (sx + 0.5) / n) / size, (py + (sy + 0.5) / n) / size)
                    square += s
                    letter += l
            square /= n * n
            mix = letter / (n * n) / square if square else 0.0
            color = [round(bg + (fg - bg) * mix) for bg, fg in zip(BACKGROUND, FOREGROUND)]
            row += bytes(color + [round(255 * square)])
        rows.append(bytes(row))
    return encode_png(size, b"".join(rows))


def encode_png(size: int, raw: bytes) -> bytes:
    def chunk(kind: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

    header = struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0)  # 8-bit RGBA
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b"")


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    for size in SIZES:
        path = OUTPUT_DIR / f"icon-{size}.png"
        path.write_bytes(render(size))
        print(f"wrote {path}")


if __name__ == "__main__":
    main()
