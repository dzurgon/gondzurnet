#!/usr/bin/env python3
"""Make the pixel-art homepage banner from static/banner.jpg.

Downsamples to WIDTH pixels wide (box filter = each block is the average of its area).
The page enlarges it with CSS `image-rendering: pixelated`, so blocks stay crisp.
Usage: deploy/pixelate.py [WIDTH]   (default 200)
"""
import sys
from pathlib import Path
from PIL import Image

root = Path(__file__).resolve().parent.parent
width = int(sys.argv[1]) if len(sys.argv) > 1 else 200
im = Image.open(root / "static/banner.jpg").convert("RGB")
small = im.resize((width, round(im.height * width / im.width)), Image.BOX)
out = root / "static/banner-pixel.png"
small.save(out, optimize=True)
print(f"wrote {out} ({small.width}x{small.height})")
