#!/usr/bin/env python3
"""Preprocess score images for Audiveris: grayscale, upscale, 300 DPI PNG.
Usage: prep-pages.py <outdir> <scale> <file1> <file2> ... [in score order]
Files are given in score order (by measure number, not upload order).
Output is page1.png, page2.png, ... in <outdir>.
Scale: 3 for ~1080px-wide images, 2 for ~1447px-wide images.
"""
import sys
import os
from PIL import Image

outdir, scale = sys.argv[1], float(sys.argv[2])
files = sys.argv[3:]
os.makedirs(outdir, exist_ok=True)
for i, f in enumerate(files, 1):
    im = Image.open(f).convert('L')
    w, h = im.size
    im2 = im.resize((int(w * scale), int(h * scale)), Image.LANCZOS)
    out = os.path.join(outdir, f'page{i}.png')
    im2.save(out, dpi=(300, 300))
    print(f'page{i} <- {os.path.basename(f)}', im2.size)
