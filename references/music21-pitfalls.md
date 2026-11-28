# music21 pitfalls

These are the traps that cost real time. Follow them in every merge script.

## Assign a new Duration, never mutate quarterLength

Setting `el.duration.quarterLength = 0.5` leaves a stale cached measure duration, so the measure still reports its old length and the Part offsets drift. Always assign a fresh object: `el.duration = duration.Duration(0.5)`. For a chord, set the duration on every note in the chord as well.

## Repair before appending

Append a measure to the Part only after all its repairs are done. The Part computes each measure's offset from the previous measures' durations, so a repair that changes a duration after the append shifts everything after it.

## Clear the measure cache after repairs

After any edit, set `m._cache = {}` on the measure. Without this the measure can report its pre-repair duration and the assert will pass on stale data.

## Notes may live inside Voice elements

A measure can hold one or more Voice objects, and the notes live inside them. Shifting or inserting by iterating `m.notesAndRests` alone can miss notes in a Voice. Use a `containers()` helper that returns the Voices when present, else the measure itself, and operate per container with offsets relative to that container.

## Clear ties

Set `el.tie = None` on every note before writing MIDI. Ties are re-articulated in MIDI, so a tied note sounds as a fresh attack. Clearing them keeps the note count honest and avoids double-length artifacts.

## Shift before you add, not after

When you add a missing note and shift the rest of the measure, shift the existing notes first, then insert the new note. Shifting after insertion moves the new note too and creates a collision at the same offset.

## Verify the total duration

After writing the MIDI, check `pretty_midi` end time against `measures * beats * 60 / tempo`. Both parts must end at the same time. A mismatch means a measure is still wrong somewhere, even if every individual assert passed.

## Never cat a binary file

Do not print a .mxl, .mid, .png or .pdf to the terminal. Use the dump and check scripts to read them, or `muse.read` for images.
