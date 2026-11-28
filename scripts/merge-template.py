#!/usr/bin/env python3
"""Merge template: build one score from Audiveris per-page MusicXML, with repairs.
Fill in RANGES, BEATS, KEY_SIG, TEMPO (and TEMPO_CHANGES if any), and the
repair cases in the loop. Repair each measure BEFORE appending it to the Part.
Run with the venv python: ~/workspace/deemo-omr/venv/bin/python merge.py
"""
from music21 import converter, stream, note, chord, tempo, meter, key, duration, pitch
import os, copy

BASE = '<workdir>/out'          # directory holding page1.mxl, page2.mxl, ...
OUT_MID = '<workdir>/<slug>.mid'
BEATS = 4.0                     # beats per measure: 4.0 for 4/4, 3.0 for 3/4
RANGES = {1: (1, 17)}            # page -> (first global measure, last global measure)
KEY_SIG = -1                    # number of flats, negative; sharps positive
TEMPO = 77                      # metronome marks per quarter
# TEMPO_CHANGES = [(measure_number, tempo), ...]  # e.g. [(165, 110)]

cache = {}
def parse_page(i):
    if i not in cache:
        cache[i] = converter.parse(os.path.join(BASE, f'page{i}.mxl'))
    return cache[i]

def page_of(g):
    for pg, (lo, hi) in RANGES.items():
        if lo <= g <= hi:
            return pg, g - lo + 1
    raise ValueError(g)

def get_measure(g, part):
    pg, lm = page_of(g)
    s = parse_page(pg)
    p = list(s.parts)[part]
    return copy.deepcopy(list(p.getElementsByClass(stream.Measure))[lm - 1])

def containers(m):
    voices = list(m.getElementsByClass(stream.Voice))
    return voices if voices else [m]

def set_dur(el, new_dur):
    el.duration = duration.Duration(new_dur)
    if el.isChord:
        for n in el.notes:
            n.duration = duration.Duration(new_dur)

def find(m, pitch_names, offset=None):
    for el in m.recurse().notes:
        names = '.'.join(n.nameWithOctave for n in el.notes) if el.isChord else el.nameWithOctave
        if names == pitch_names and (offset is None or abs(el.getOffsetInHierarchy(m) - offset) < 0.01):
            return el
    return None

def add_note(m, pitches, dur, offset):
    el = note.Note(pitches[0]) if len(pitches) == 1 else chord.Chord(pitches)
    el.duration = duration.Duration(dur)
    m.insert(offset, el)
    return el

def shift_from(m, start, delta):
    for cont in containers(m):
        for el in list(cont.notesAndRests):
            if el.offset >= start - 1e-6:
                cont.setElementOffset(el, el.offset + delta)

def build_hand_measure(events):
    """events: list of (pitches, dur, offset). pitches str or list."""
    m = stream.Measure(number=0)
    for pitches, dur, off in events:
        add_note(m, pitches if isinstance(pitches, list) else [pitches], dur, off)
    m._cache = {}
    return m

# --- hand-built measures, keyed by (global measure, part) ---
HAND = {
    # (24, 0): [(['F4', 'F5'], 0.25, 0.0), ...],
}

LAST_MEASURE = max(hi for _, hi in RANGES.values())
parts = [stream.Part(), stream.Part()]
for part in (0, 1):
    for g in range(1, LAST_MEASURE + 1):
        if (g, part) in HAND:
            m = build_hand_measure(HAND[(g, part)])
        else:
            m = get_measure(g, part)
        for el in m.recurse().notes:
            el.tie = None  # ties re-articulate in MIDI
        # --- repairs go here, e.g. ---
        # if part == 0 and g == 11:
        #     el = find(m, 'D4.F4', 1.5)
        #     assert el is not None
        #     set_dur(el, 0.5)
        #     shift_from(m, 2.5, -0.5)
        # if part == 1 and g == 2:
        #     add_note(m, ['F1', 'F2'], 4.0, 0.0)
        m._cache = {}
        d = m.duration.quarterLength
        assert abs(d - BEATS) < 0.01, f'm{g} P{part} dur {d} after repair'
        parts[part].append(m)
print(f'all {LAST_MEASURE} measures x 2 parts = {BEATS} beats')

score = stream.Score()
score.insert(0, meter.TimeSignature(f'{int(BEATS)}/4'))
score.insert(0, key.KeySignature(KEY_SIG))
score.insert(0, tempo.MetronomeMark(number=TEMPO))
for i, P in enumerate(parts):
    P.id = f'P{i}'
    score.insert(0, P)
# tempo changes: apply after building, at the target measure's offset
# for mnum, bpm in TEMPO_CHANGES:
#     score.insert((mnum - 1) * BEATS, tempo.MetronomeMark(number=bpm))

import pretty_midi
score.write('midi', OUT_MID)
pm = pretty_midi.PrettyMIDI(OUT_MID)
print('instruments:', len(pm.instruments))
tot = 0
for inst in pm.instruments:
    print(f'  notes={len(inst.notes)} pitch {min(n.pitch for n in inst.notes)}-'
          f'{max(n.pitch for n in inst.notes)} end={max(n.end for n in inst.notes):.2f}s')
    tot += len(inst.notes)
print('total notes:', tot)
print('tempo changes:', pm.get_tempo_changes())
print('duration:', pm.get_end_time())
print('expected:', LAST_MEASURE * BEATS * 60 / TEMPO)
