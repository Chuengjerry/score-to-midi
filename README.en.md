# score-to-midi

[中文](README.md)

Turn photos or scans of piano sheet music into a verified MIDI file, using Audiveris optical music recognition plus music21 repair and verification.

This is a skill for an AI agent (Muse, Claude, Codex, or any agent that loads skills from a directory). It was built from three real pieces converted end to end, and the same steps produced all three.

## What it does

- Read score images, order the pages by measure number, and note the tempo, time signature, and key signature.
- Preprocess each page (grayscale, upscale, 300 DPI) and run Audiveris in headless batch mode to get MusicXML.
- Check every measure against the expected beat count and list the bad ones.
- Diagnose each bad measure against a crop of the original image and against parallel measures, then repair it by hand.
- Merge all pages into one score, write the MIDI, and verify the total duration against `measures * beats * 60 / tempo`.
- Optionally render an MP3 preview with a small numpy piano synthesis.

## Requirements

- **Audiveris 5.11.0.** Download the ubuntu24.04 `.deb` from the [Audiveris GitHub releases](https://github.com/Audiveris/audiveris/releases) and unpack it with `dpkg-deb -x audiveris-5.11.0-ubuntu24.04-x86_64.deb <dir>`. The skill runs it with its bundled JRE, so no system Java is needed.
- **Python 3 with music21 and pretty_midi.** `pip install music21 pretty_midi`. ffmpeg is needed only for the MP3 preview.

## Install

Copy this folder into your agent's custom skills directory as `score_to_midi`:

```bash
git clone https://github.com/Chuengjerry/score-to-midi.git
cp -r score-to-midi ~/workspace/custom-skills/score_to_midi
```

The folder name must use underscores (`score_to_midi`) to match `skill.yaml`.

## Use

Ask the agent to convert a score, for example: "Turn these score images into a MIDI file." The agent follows `SKILL.md`:

1. Read the score and order the pages by measure number.
2. Preprocess and run Audiveris (`scripts/prep-pages.py`, `scripts/run-audiveris.sh`).
3. Check every measure (`scripts/check-measures.py`) and diagnose the bad ones (`scripts/dump-measure.py`, `scripts/crop-page.py`).
4. Repair the bad measures using the patterns in `references/repair-patterns.md`, minding the music21 pitfalls in `references/music21-pitfalls.md`.
5. Merge and verify (`scripts/merge-template.py`), render a preview if wanted (`scripts/render-preview.py`).

## What is inside

| Path | What it is |
| --- | --- |
| `SKILL.md` | The full workflow, in order. |
| `skill.yaml` | Skill metadata (name, title, description). |
| `scripts/run-audiveris.sh` | Runs Audiveris 5.11.0 in headless batch mode and exports MusicXML. |
| `scripts/prep-pages.py` | Grayscale, upscale, and save pages as 300 DPI PNGs. |
| `scripts/check-measures.py` | Reports per-page measure counts and every off measure. |
| `scripts/dump-measure.py` | Dumps one measure's offset, duration, and pitches for diagnosis. |
| `scripts/crop-page.py` | Crops a region of a score image for visual checking. |
| `scripts/merge-template.py` | Merge template: repairs, score assembly, MIDI write, and verification. |
| `scripts/render-preview.py` | Renders a MIDI file to a WAV preview with numpy piano synthesis. |
| `references/repair-patterns.md` | Eight OMR error patterns seen in real pieces, and how to fix each. |
| `references/music21-pitfalls.md` | The music21 traps that silently corrupt a merge. |

## Known limits

- Ties sound as fresh attacks in MIDI; the skill clears them rather than merging.
- Dense passages with many sixteenth notes are rebuilt by hand from the image, so a wrong note is possible. Report the bar number and it can be fixed against the original.
- Recognition quality follows image quality. A clean, straight scan needs far fewer repairs than a blurry photo.

## Provenance

Built from three piano scores converted in November 2026: a Deemo piece (116 measures), a 168-measure piece with a mid-piece tempo change, and a 102-measure piece with merged final measures. All three shipped as verified MIDI files.
