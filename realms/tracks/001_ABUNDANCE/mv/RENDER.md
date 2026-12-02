# REALMS 001 · ABUNDANCE: how the released files were made

The five files on the release `realms-001` (SHA-256 in `../DUET_ORDERS.md`, QC in `../qc/`) came from two renders, both
at 24 fps, `--crf=12 --muted --concurrency=2`:

| Files | Render | Branch and commit | Script |
| --- | --- | --- | --- |
| `_youtube` | v1 | `claude/abundance-full-build` (PR #261, `a6c3303`) | `run/pipeline.sh` |
| `_vertical`, `_cut3m`, `_hook`, `_short` | v2 | `claude/abundance-v2-polish` (PR #262, `49382aa`) | `run/v2.sh` (it copies the v1 `_youtube` across) |

`run/cut3m.sh` is an earlier cut3m-only redo between the two; its output was replaced by the v2 cut3m.

## Inputs (this folder)

- `../songs/abundance_aade0467_4m58.flac`: the master; `../lyrics.txt`: the sheet the captions are checked against.
- `timing.json`: the captions, word by word (`remotion/scripts/realms_align.py`); there is no separate captions file.
  `sections.json` pins section starts and `songmap.json` holds the measured beats, bars and sections every cut follows.
- `realm.json`: world `video`, look, mark, Short window, reel windows and gain.
- `animate/`: the source for the two background plates, built with
  `node .claude/skills/animate/scripts/plate.mjs renders/animate/001_ABUNDANCE <out> --format 16:9|9:16`
  after copying `mv/animate` to `renders/animate/001_ABUNDANCE`. The built plates (about 1.8 GB) are not in git; they are
  in the project folder at `realms/_inputs/001_ABUNDANCE/plates/` as tar parts (join with `cat <name>.tar.part* | tar xf -`).
- `song.json`: the copy `realms-prep` generated for the render. `npm run realms:prep -- 001` regenerates it; without the
  plates it runs with `--no-plates` and matches it except for `realm.plates`.

## Audio

Binaural DreamForge, key-locked to D4: L 293.665 Hz / R 302.665 Hz, 9 Hz beat (alpha), from
`npm run freq:binaural -- --protocol DreamForge realms/tracks/001_ABUNDANCE/songs/abundance_aade0467_4m58.flac --out <dir>`,
renamed to `REALMS_001_ABUNDANCE_DreamForge_L293.7-R302.7Hz_9Hz-alpha_binaural.wav`. Measurements: `../binaural_dreamforge.report.json`.

## Finish

Each master is muxed with `node scripts/realms-mux.mjs 001_ABUNDANCE <role> <master> <wav> <out>` from `remotion/`
(H.264 CRF 18 slow, TV range BT.709, AAC 48 kHz). The released `_youtube` and `_vertical` are these full-quality files.
`run/shrink_full.sh` made the 9 Mbps copies that were sent for review in chat; those copies are not on the release.

`run/contrast3.py`, `contrast4.py`, `still_contrast.py` and `contrast2.py` are the caption-contrast checks that were run.
All the scripts hard-code the render session's paths and browser; swap them for your clone's.
`remotion/scripts/realms-render.sh 001_ABUNDANCE` (PR #270) runs the same five renders.

## Check

```
npm run realms:prep -- 001
npm run realms:qc -- 001 <the five files>
```
