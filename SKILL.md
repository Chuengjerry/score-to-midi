# Turn a score image into a MIDI file

Use this skill when the user sends photos or scans of piano sheet music and asks for a MIDI file. It covers the whole pipeline from the images to a verified MIDI, including the repairs that optical music recognition usually needs. It was built from three real pieces and the same steps produced all three.

## Set up the tools

- Install Audiveris 5.11.0 once and keep it in the workspace, because a virtual machine replacement wipes /opt and /tmp. Download the ubuntu24.04 .deb from the Audiveris GitHub releases page and unpack it with `dpkg-deb -x audiveris-5.11.0-ubuntu24.04-x86_64.deb ~/workspace/audiveris/pkg`.

- Run Audiveris with its bundled JRE, not a system Java, using `~/workspace/custom-skills/score_to_midi/scripts/run-audiveris.sh`. The script calls `lib/runtime/bin/java` with `-Xmx1024m` and the jars in `lib/app/`, in headless batch mode with `-export`. Keep the heap at 1024 MB because memory is tight.

- Use the Python venv at `~/workspace/deemo-omr/venv/bin/python`, which already has music21 and pretty_midi. Recreate it with `python3 -m venv <dir>` and `<dir>/bin/pip install music21 pretty_midi` when it is missing.

## Read the score and order the pages

- Read every image with `muse.read` before you run anything, and note the title, the tempo marking, the time signature, the key signature, and the measure number printed at the start of each system.

- Reorder the pages by measure number, because uploaded files often arrive out of order. Build a page to measure map, such as page 1 holds measures 1 to 17 and page 2 holds measures 18 to 35, and write down the expected measure count for each page.

- Create one work directory per piece, such as `~/workspace/<slug>-omr/`, with `pages/` for the preprocessed images and `out/` for the Audiveris output. Keep the original images untouched.

## Preprocess and run the recognition

- Preprocess each page with `~/workspace/custom-skills/score_to_midi/scripts/prep-pages.py`, giving the files in score order. It converts to grayscale, upscales, and saves a 300 DPI PNG. Use scale 3 for images around 1080 pixels wide and scale 2 for images around 1447 pixels wide.

- Run `run-audiveris.sh` on one page at a time and let each run finish before the next, because a page takes about a minute and memory is limited. The output for a page is a `.mxl` file in the out directory.

- Confirm each page produced a `.mxl` file. When a page fails, rerun that page alone before you continue.

## Check every measure and diagnose the bad ones

- Run `~/workspace/custom-skills/score_to_midi/scripts/check-measures.py` with the out directory, the beats per measure, and the page ranges. It prints each page's measure count and every measure whose duration differs from the expected beats.

- Treat a measure count mismatch as a real problem, not a rounding error. A page with one measure too few usually means two measures were merged into one.

- For each off measure, dump its contents with `~/workspace/custom-skills/score_to_midi/scripts/dump-measure.py` and crop the original image at that measure with `~/workspace/custom-skills/score_to_midi/scripts/crop-page.py`. Compare the dump against the crop before you decide on a fix.

- Check parallel measures first, because a figure that repeats elsewhere in the piece usually has a clean recognition somewhere. A parallel measure gives you the correct rhythm and pitches for a garbled one.

## Repair the bad measures

- Repair each measure by hand in the merge script, using the patterns in [repair patterns](references/repair-patterns.md). The common cases are a dotted note read as plain, a measure shifted by half a beat, an empty measure, a wrong accidental, one missing note in a run, a garbled dense passage, two measures merged into one, and duplicated notes at one offset.

- Rebuild a garbled measure from scratch rather than patching it note by note. Set the rhythm from the image beaming on a sixteenth note grid, take the pitches from the OMR dump, and use a parallel measure as the template.

- Read the music21 pitfalls in [music21 pitfalls](references/music21-pitfalls.md) before you write any repair, because three of them silently corrupt the result.

## Merge, verify and render a preview

- Copy `~/workspace/custom-skills/score_to_midi/scripts/merge-template.py` into the work directory and fill in the page ranges, the beats per measure, the key signature, the tempo, and the repairs. Add a tempo change when the score changes tempo partway through.

- Run the merge with the venv python. It asserts every measure totals exactly the beats per measure, then writes the MIDI and prints the note count, the pitch range, the tempo changes, and the total duration.

- Verify the total duration against `measures * beats * 60 / tempo` in seconds, and confirm both parts end at the same time. A mismatch means a measure is still wrong somewhere.

- Render an MP3 preview only when the user wants one, using `~/workspace/custom-skills/score_to_midi/scripts/render-preview.py` followed by ffmpeg to encode MP3. The preview is a numpy synthesis, not a real piano, so it is for checking wrong notes, not for listening pleasure.

## Deliver

- Put the MIDI in `~/workspace/your_files/` and attach it directly when the user asked for MIDI only. Package a MIDI plus an MP3 preview as a zip when both are wanted, and use ASCII filenames inside the zip because Chinese filenames get mangled by the zip encoding.

- Tell the user what you repaired and where, in one short list. State the honest limits, that ties sound as fresh attacks in MIDI, that dense passages were rebuilt by hand, and that a wrong note can be fixed if they report the bar number.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Ask the user for a cleaner scan when the image is blurry or skewed, because recognition quality follows image quality and a clean page needs far fewer repairs.

- Offer to split a long piece into sections and verify each section separately when the piece has more than about 150 measures, because a single error is easier to find in a small batch.

- Check the preview by ear yourself before delivery when the user asked for one, because a silent or clipped preview means the render failed even when the MIDI is fine.
