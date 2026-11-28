#!/usr/bin/env python3
"""Crop a region of a score image for visual checking against OMR output.
Usage: crop-page.py <image> <x0> <y0> <x1> <y1> <output> [scale]
Box coordinates are fractions of width/height (0 to 1). Default scale 2.5.
"""
import sys
from PIL import Image

image, x0, y0, x1, y1, out = sys.argv[1:7]
scale = float(sys.argv[7]) if len(sys.argv) > 7 else 2.5
im = Image.open(image)
w, h = im.size
c = im.crop((int(float(x0) * w), int(float(y0) * h),
             int(float(x1) * w), int(float(y1) * h)))
c = c.resize((int(c.width * scale), int(c.height * scale)), Image.LANCZOS)
c.save(out)
print(out, c.size)
