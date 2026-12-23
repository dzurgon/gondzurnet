#!/usr/bin/env python3
"""Make the pixel-art homepage banner from static/banner.jpg.

Downsamples to WIDTH pixels wide (box filter = each block is the average of its area),
then adds a little grayscale grain per block (NOISE = std-dev on a 0-255 scale; 0 = none).
The page enlarges it with CSS `image-rendering: pixelated`, so blocks stay crisp.
Usage: deploy/pixelate.py [WIDTH] [NOISE]   (defaults 400 2.7)
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image

root = Path(__file__).resolve().parent.parent
width = int(sys.argv[1]) if len(sys.argv) > 1 else 400
noise = float(sys.argv[2]) if len(sys.argv) > 2 else 2.7
im = Image.open(root / "static/banner.jpg").convert("RGB")
small = im.resize((width, round(im.height * width / im.width)), Image.BOX)
if noise > 0:
    a = np.asarray(small, dtype=float)
    grain = np.random.default_rng(0).normal(0, noise, a.shape[:2])[..., None]  # same for R,G,B: no color speckle
    small = Image.fromarray(np.clip(a + grain, 0, 255).round().astype(np.uint8))
out = root / "static/banner-pixel.png"
small.save(out, optimize=True)
print(f"wrote {out} ({small.width}x{small.height}, noise {noise})")
