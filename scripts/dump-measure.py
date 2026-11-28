#!/usr/bin/env python3
"""Dump one measure's contents (offset, duration, pitches) for diagnosis.
Usage: dump-measure.py <page.mxl> <local_measure_1based> <part 0|1>
"""
import sys
from music21 import converter, stream

path, lm, pi = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
s = converter.parse(path)
p = list(s.parts)[pi]
m = list(p.getElementsByClass(stream.Measure))[lm - 1]
evs = []
for el in m.recurse().notesAndRests:
    off = el.getOffsetInHierarchy(m)
    if el.isRest:
        nm = 'R'
    elif el.isChord:
        nm = '.'.join(n.nameWithOctave for n in el.notes)
    else:
        nm = el.nameWithOctave
    evs.append((round(off, 2), round(el.duration.quarterLength, 2), nm))
evs.sort()
print(f'{path} lm{lm} P{pi} ({m.duration.quarterLength}):',
      ' | '.join(f'{o}:{d}:{n}' for o, d, n in evs))
