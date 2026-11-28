# OMR repair patterns

Every pattern below was seen in a real piece and fixed by hand. Diagnose first with `dump-measure.py` and a crop of the original image, then repair. Never guess a fix from the OMR dump alone.

## Dotted note read as plain

A dotted note loses its dot. In 3/4 a dotted half (3.0) arrives as a half (2.0) and the measure reads short. In 4/4 a dotted quarter (1.5) arrives as a quarter (1.0).

Fix it by setting the note to the dotted duration and shifting the rest of the measure by the difference. Confirm the dot is visible in the crop before you change anything.

## Whole measure shifted by half a beat

The measure starts with a phantom rest and every note sits 0.5 beats late. The total duration is still correct, so the duration check does not catch it. The notes themselves are right, only the offsets are wrong.

Spot it by comparing the measure against a parallel measure with the same figure. The first note of the next measure often starts at the wrong place too. Fix it by shifting every note in the measure by -0.5.

## Empty measure

A measure reads 0.0 beats. The notes are there in the image but Audiveris missed them, usually very low bass notes sitting several ledger lines below the staff.

Crop the image at that measure and read the pitches from the noteheads. Add the notes by hand with `add_note`, using the notehead heights and any tie into the next measure as the guide.

## Wrong accidental

A sharp is read as a flat (or the reverse). The rhythm and duration are fine, only the pitch is wrong. It usually shows up inside a chord that should spell a familiar harmony.

Check the chord against the harmony of the passage and against the parallel measure. Repitch the wrong note with `pitch.Pitch`.

## One note missing from a run

A run of sixteenth notes is one note short and the measure reads short by exactly 0.25. The remaining notes keep the right pitches and spacing, so the gap is visible in the dump.

Find the gap by laying the run against its parallel measure or the alternating pattern it follows. Add the missing note at the gap offset, then shift the notes after it by +0.25.

## Dense passage garbled

A fast passage with many sixteenth notes and chords comes back with impossible durations (0.12, 0.75), duplicated notes at the same offset, and notes past the barline. The pitch set is usually still trustworthy, the rhythm is not.

Rebuild the whole measure by hand. Use the image beaming to set the rhythm on a sixteenth-note grid, the OMR pitch set for the notes, and a parallel measure with the same figure as the template. Assert the rebuilt measure totals exactly the beats per measure.

## Two measures merged into one

The last measure of a page absorbs the next measure. The page then reports one measure fewer than expected and the merged measure is far over length.

Split the content by hand. Rebuild each measure separately from the image, using the barline position to decide which notes belong where. The first measure usually ends on a tied or dotted chord.

## Duplicated notes at one offset

The same pitch appears twice at the same offset, often at a chord boundary. The measure reads long by the duplicated duration.

Delete one copy, or rebuild the measure by hand when the duplicates are entangled with other errors.
