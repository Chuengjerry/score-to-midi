#!/usr/bin/env python3
"""Check Audiveris MusicXML output: measure counts per page and off measures.
Usage: check-measures.py <outdir> <beats_per_measure> <page_ranges>
  <outdir>: directory holding page1.mxl, page2.mxl, ...
  <beats_per_measure>: 4.0 for 4/4, 3.0 for 3/4
  <page_ranges>: comma list of page:lo-hi, e.g. 1:1-17,2:18-35,3:36-53
Prints per-part measure counts and every measure whose duration differs
from <beats_per_measure> by more than 0.01.
"""
import sys
import os
from music21 import converter, stream

outdir = sys.argv[1]
beats = float(sys.argv[2])
ranges = {}
for token in sys.argv[3].split(','):
    pg, span = token.split(':')
    lo, hi = span.split('-')
    ranges[int(pg)] = (int(lo), int(hi))

for pg in sorted(ranges):
    lo, hi = ranges[pg]
    path = os.path.join(outdir, f'page{pg}.mxl')
    s = converter.parse(path)
    expect = hi - lo + 1
    print(f'--- page{pg} (global m{lo}-{hi}, expect {expect}) ---')
    for pi, p in enumerate(s.parts):
        ms = list(p.getElementsByClass(stream.Measure))
        bad = [(i + 1, round(m.duration.quarterLength, 2))
               for i, m in enumerate(ms) if abs(m.duration.quarterLength - beats) > 0.01]
        print(f'  P{pi}: {len(ms)} measures, off: {bad}')
