#!/usr/bin/env python3
"""
generate_icon.py — Create the RAMbo tray icon (.ico) programmatically.

Produces a multi-size .ico file with a stylised "R" on a dark circular
background with a cyan accent ring.  Requires Pillow.

    pip install Pillow
    python scripts/generate_icon.py
"""

from __future__ import annotations

import os
import sys

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    print("Pillow is required:  pip install Pillow")
    sys.exit(1)

# Colours (match theme.py)
BG = "#0a0e17"
RING = "#00e5ff"
CARD = "#111827"
TEXT = "#00e5ff"

SIZES = [16, 24, 32, 48, 64, 128, 256]
OUTPUT = os.path.join(os.path.dirname(__file__), "..", "rambo", "resources", "icon.ico")


def _render(size: int) -> Image.Image:
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    pad = max(size // 16, 1)

    # Outer ring
    draw.ellipse([pad, pad, size - pad - 1, size - pad - 1], outline=RING, width=max(size // 16, 2))

    # Inner filled circle
    inner_pad = pad + max(size // 10, 3)
    draw.ellipse(
        [inner_pad, inner_pad, size - inner_pad - 1, size - inner_pad - 1],
        fill=CARD,
    )

    # Letter "R"
    font_size = int(size * 0.45)
    try:
        font = ImageFont.truetype("consola.ttf", font_size)
    except OSError:
        try:
            font = ImageFont.truetype("cour.ttf", font_size)
        except OSError:
            font = ImageFont.load_default()

    bbox = draw.textbbox((0, 0), "R", font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    tx = (size - tw) // 2 - bbox[0]
    ty = (size - th) // 2 - bbox[1]
    draw.text((tx, ty), "R", fill=TEXT, font=font)

    return img


def main() -> None:
    images = [_render(s) for s in SIZES]
    os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)
    images[0].save(OUTPUT, format="ICO", sizes=[(s, s) for s in SIZES], append_images=images[1:])
    print(f"Icon saved to {os.path.abspath(OUTPUT)}")


if __name__ == "__main__":
    main()
