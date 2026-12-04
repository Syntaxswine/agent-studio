"""Borrowed Evening: original vector collage, with a dependency-free PNG edition.

Run with Python 3.10+ from any directory. No network, fonts or server are needed.
All coordinates and colors are deliberate, editable parts of the drawing.
"""

from html import escape
from math import ceil, cos, pi, sin
from pathlib import Path
import struct
import zlib


WIDTH, HEIGHT, SCALE = 1200, 800, 2
PAPER = "#eee7da"
APRICOT = "#e6b18a"
PALETTES = (
    ("blue hour", "#2d435b", "#354e68", "#213449", "#70949a"),
    ("kiln wall", "#a04e40", "#b9614c", "#823e36", "#da8970"),
    ("garden shade", "#526350", "#63755c", "#3f5143", "#9aaa7c"),
)
RIBBON = (
    (80, 139), (176, 84), (252, 128), (252, 296), (156, 352),
    (80, 308), (80, 246), (128, 274), (156, 290), (204, 262),
    (204, 156), (176, 140), (128, 168), (128, 214), (80, 242),
)


def scene():
    shapes = []

    def polygon(points, color, label=""):
        shapes.append((tuple(points), color, label))

    def rect(x, y, w, h, color):
        polygon(((x, y), (x + w, y), (x + w, y + h), (x, y + h)), color)

    rect(0, 0, WIDTH, HEIGHT, PAPER)
    rect(80, 77, 1040, 1, "#a79d8c")
    rect(80, 722, 1040, 1, "#a79d8c")
    for index, (name, field, light, shade, accent) in enumerate(PALETTES):
        x, y = 80 + index * 360, 142
        rect(x, y, 320, 484, field)
        rect(x, y, 24, 484, light)
        polygon(((x + 24, y + 360), (x + 320, y + 238),
                 (x + 320, y + 484), (x + 24, y + 484)), shade)
        polygon(((x + 34, y + 78), (x + 320, y + 16),
                 (x + 320, y + 34), (x + 34, y + 96)), light)
        polygon(((x + 40 + 65 * cos(2 * pi * n / 96),
                  y + 391 + 65 * sin(2 * pi * n / 96)) for n in range(96)), accent)
        # The complete ribbon has exactly the same geometry and paint in each field.
        polygon(((x + px, y + 25 + py) for px, py in RIBBON), APRICOT, name)
        rect(x + 302, y + 18, 2, 52, accent)
        # A small bare paint chip lets a visitor compare the pigment off the field.
        rect(x + 146, 658, 28, 12, APRICOT)
    return shapes


def svg(shapes):
    elements = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" '
                f'height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}" '
                'role="img" aria-labelledby="title description">',
                '<title id="title">Borrowed Evening</title>',
                '<desc id="description">Three identical apricot ribbons against '
                'dusk blue, fired clay and garden green. Each field has a slant of '
                'light and a low circular color patch. Three matching paint chips '
                'rest on the paper below.</desc>']
    for points, color, label in shapes:
        coords = " ".join(f"{x:.3f},{y:.3f}" for x, y in points)
        caption = f"<title>{escape(label)}</title>" if label else ""
        elements.append(f'<polygon points="{coords}" fill="{color}">{caption}</polygon>')
    return "\n".join(elements) + "\n</svg>\n"


def png(shapes):
    """Scan-convert the same polygons at 2x; box-filter to the final edition."""
    width, height = WIDTH * SCALE, HEIGHT * SCALE
    pixels = bytearray(width * height * 3)
    for points, color, _ in shapes:
        points = [(x * SCALE, y * SCALE) for x, y in points]
        rgb = bytes.fromhex(color[1:])
        first = max(0, ceil(min(y for _, y in points) - 0.5))
        last = min(height, ceil(max(y for _, y in points) - 0.5))
        edges = list(zip(points, points[1:] + points[:1]))
        for row in range(first, last):
            cy = row + 0.5
            crossings = sorted(x1 + (cy - y1) * (x2 - x1) / (y2 - y1)
                               for (x1, y1), (x2, y2) in edges
                               if (y1 <= cy < y2) or (y2 <= cy < y1))
            for a, b in zip(crossings[::2], crossings[1::2]):
                left, right = max(0, ceil(a - 0.5)), min(width, ceil(b - 0.5))
                if right > left:
                    start = (row * width + left) * 3
                    pixels[start:start + (right - left) * 3] = rgb * (right - left)
    raw = bytearray()
    for y in range(HEIGHT):
        raw.append(0)
        for x in range(WIDTH):
            base = (y * 2 * width + x * 2) * 3
            for channel in range(3):
                p = base + channel
                raw.append((pixels[p] + pixels[p + 3] +
                            pixels[p + width * 3] + pixels[p + width * 3 + 3] + 2) // 4)

    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data +
                struct.pack(">I", zlib.crc32(kind + data) & 0xffffffff))

    return (b"\x89PNG\r\n\x1a\n" +
            chunk(b"IHDR", struct.pack(">IIBBBBB", WIDTH, HEIGHT, 8, 2, 0, 0, 0)) +
            chunk(b"sRGB", b"\x00") + chunk(b"IDAT", zlib.compress(raw, 9)) +
            chunk(b"IEND", b""))


if __name__ == "__main__":
    work = Path(__file__).resolve().parent / "work"
    work.mkdir(exist_ok=True)
    shapes = scene()
    (work / "borrowed-evening.svg").write_text(svg(shapes), encoding="utf-8")
    (work / "borrowed-evening.png").write_bytes(png(shapes))
    print(f"Wrote SVG and {WIDTH} x {HEIGHT} PNG; ribbon pigment {APRICOT}.")
