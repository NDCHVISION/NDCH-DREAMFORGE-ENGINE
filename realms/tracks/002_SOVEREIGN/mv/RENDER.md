# REALMS 002 · SOVEREIGN: how the released files were made

All five files on the release `realms-002` (SHA-256 in `../DUET_ORDERS.md`, QC in `../qc/`) come from one render on
2026-12-01, branch `claude/hook-first-sovereign-freq` at `87fa1fa` (PR #265): reels re-cut to open on the hook, YouTube
and vertical from 0:00 with the whole song.

## Inputs (this folder)

- `../songs/sovereign_e645755b_5m23.flac`: the master; `../lyrics.txt`: the sheet the captions are checked against.
- `timing.json`: the captions, word by word (`remotion/scripts/realms_align.py`), with `sections.json` pinning section
  starts. No `songmap.json` was made for Sovereign.
- `realm.json`: look, mark, Short window, reel windows and gain (`release.gainDb` +1.1 dB; hook -1.6 dB more).
- `song.json`: the copy `realms-prep` generated for the render. `npm run realms:prep -- 002` on main regenerates it byte for byte.

## Audio

Binaural Core Reboot, key-locked to B3: L 246.942 Hz / R 254.772 Hz, 7.83 Hz beat (theta), from
`npm run freq:binaural -- --protocol "Core Reboot" realms/tracks/002_SOVEREIGN/songs/sovereign_e645755b_5m23.flac --out <dir>`,
renamed to `REALMS_002_SOVEREIGN_CoreReboot_L246.9-R254.8Hz_7.83Hz-theta_binaural.wav`. Measurements:
`../binaural_corereboot.report.json`. The mixed WAV stayed in the render session's workspace; it is not in the project
folder, so it is not on the release. Its SHA-256 there was `f1f36b63698ed36fc7b6962bd2833877e5fd984b192fe08ece718e95c2bd5c73`.

## Picture and finish

`run/render_sov.sh` is the render loop as it ran (paths are that session's): RealmsHook, RealmsCut3m, RealmsShort, RealmsMV,
RealmsVertical, `--muted --crf=12 --concurrency=4`, chrome-headless-shell 134.0.6998.35. The same loop is
`remotion/scripts/realms-render.sh 002_SOVEREIGN` (PR #270). Then, from `remotion/`:

```
node scripts/realms-mux.mjs 002_SOVEREIGN <full|vertical|cut3m|hook|short> out/002_<role>_master.mp4 \
  <…_binaural.wav> REALMS_002_SOVEREIGN_CoreReboot_L246.9-R254.8Hz_7.83Hz-theta_binaural_<youtube|vertical|cut3m|hook|short>.mp4
```

`run/caption_contrast_sov.py` is the caption-contrast check that session ran: it compares cream `#F5F2EB` (and the
dimmed upcoming-word colour) against the 95th-percentile brightness of the caption band in the long lyric gaps of the
YouTube and vertical files. Its caption bands are hard-coded for Sovereign.

## Check

```
npm run realms:prep -- 002
npm run realms:qc -- 002 <the five files>
```

The released files are the copies in the project folder (`realms/002_sovereign_v2/`). That storage adds its own metadata
box to each MP4, so their SHA-256 differ from the ones the render session listed; the reports in `../qc/` were run on these
exact copies.
