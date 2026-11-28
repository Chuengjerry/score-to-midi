#!/usr/bin/env python3
"""Render a MIDI file to a simple piano-ish WAV preview (numpy synthesis).
Usage: render-preview.py <input.mid> <output.wav>
Then convert to MP3 with: ffmpeg -y -loglevel error -i out.wav -codec:a libmp3lame -q:a 4 out.mp3
"""
import sys
import numpy as np
import pretty_midi

MIDI_IN, OUT = sys.argv[1], sys.argv[2]
SR = 22050

pm = pretty_midi.PrettyMIDI(MIDI_IN)
dur = pm.get_end_time() + 1.5  # + tail
buf = np.zeros(int(dur * SR), dtype=np.float64)

# piano-ish: harmonics with fast attack, exponential decay; slightly brighter for high notes
HARMS = [(1, 1.0), (2, 0.45), (3, 0.22), (4, 0.12), (5, 0.06)]
for inst in pm.instruments:
    for n in inst.notes:
        freq = 440.0 * 2 ** ((n.pitch - 69) / 12)
        t0 = int(n.start * SR)
        t1 = min(len(buf), int((n.end + 1.2) * SR))
        if t1 <= t0:
            continue
        t = np.arange(t1 - t0) / SR
        decay = np.exp(-t * (2.2 + n.pitch / 28.0))
        # gentle lowpass-ish: higher harmonics decay faster
        sig = np.zeros(t1 - t0)
        for h, a in HARMS:
            sig += a * np.sin(2 * np.pi * freq * h * t) * np.exp(-t * (h - 1) * 1.2)
        sig *= decay
        # velocity scaling
        sig *= (n.velocity / 100.0) * 0.5
        buf[t0:t1] += sig

# normalize to avoid clipping
peak = np.max(np.abs(buf))
if peak > 0:
    buf *= 0.9 / peak
pcm = (buf * 32767).astype(np.int16)
import wave
with wave.open(OUT, 'wb') as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(pcm.tobytes())
print('wrote', OUT, f'{dur:.1f}s')
