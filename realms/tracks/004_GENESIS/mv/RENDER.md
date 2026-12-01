# REALMS 004 · GENESIS: how the released files were made

The five files on the release `realms-004` (SHA-256 in `../DUET_ORDERS.md`, QC in `../qc/`) came from two renders:

| File | Render | Branch and commit | What changed |
| --- | --- | --- | --- |
| `_youtube`, `_vertical`, `_short` | v2, 2026-11-30 | `claude/realms-001-look-test-004-v2` (PR #256, `9dec6f5`) | caption pool and shadow, flat mark, title line, +1.3 dB, TV range |
| `_cut3m`, `_hook` | v3, 2026-11-30 | `claude/review-notes-hook-cuts` (PR #259, `4354e94`) | reels open on the hook: cut3m 0:54.9–3:07.6, hook 2:27.3–2:48.6 |

## Inputs (this folder)

- `../songs/genesis_5ddb2136_3m27.flac`: the master; `../lyrics.txt`: the sheet the captions are checked against.
- `timing.json`: the captions, word by word, from `python remotion/scripts/realms_align.py realms/tracks/004_GENESIS`
  (pocketsphinx), with `sections.json` pinning section starts. Genesis was timed this way; no `songmap.json` was made for it.
- `realm.json`: title, palette, look, mark, Short window (`short`), reel windows and gain (`release`).
- `song.json`: what `npm run realms:prep -- 004` generates from the three above. Regenerated on 2026-12-01 from
  main; it matches the copy in `remotion/public/realms/` byte for byte, and `realms:qc` passes all five released
  files against it (`../qc/`). The render-time copies of song.json were not kept, so that pass is the evidence that
  the timing, windows and gain are the ones the files were made with.

## Audio

Binaural DreamForge, L 285 Hz / R 294 Hz, 9 Hz beat (alpha), laid under the master with
`npm run freq:binaural -- --protocol DreamForge realms/tracks/004_GENESIS/songs/genesis_5ddb2136_3m27.flac --out <dir>`,
then `TEST_DreamForge_binaural.wav` renamed to `REALMS_004_GENESIS_DreamForge_L285-R294Hz_9Hz-alpha_binaural.wav`.
The key detector could not call the key (D# vs A# major), so the bed kept the protocol base (285 Hz); the measurements are
in `../binaural_dreamforge.report.json`. That WAV (59 MB, too big for git) is on the release `realms-004` beside the videos,
with its SHA-256 in `../DUET_ORDERS.md`.

## Picture and finish

From `remotion/` (Remotion 4.0.547, `remotion/package-lock.json`; chrome-headless-shell 134.0.6998.35 where Remotion's own
Chrome download is unreachable):

```
npm run realms:prep -- ../realms/tracks/004_GENESIS
bash scripts/realms-render.sh 004_GENESIS [chrome-headless-shell]      # five muted masters, --crf=12, 30 fps
node scripts/realms-mux.mjs 004_GENESIS <full|vertical|cut3m|hook|short> out/004_<role>_master.mp4 \
  <REALMS_004_GENESIS_DreamForge_L285-R294Hz_9Hz-alpha_binaural.wav> \
  REALMS_004_GENESIS_DreamForge_L285-R294Hz_9Hz-alpha_binaural_<youtube|vertical|cut3m|hook|short>.mp4
```

`run/genesis_render_v2.sh` is the script the v2 render actually ran (Short, vertical and 16:9 masters at `--concurrency=3`,
then the muxes; its paths are that session's). Its cut3m line is the old v2 reel, cut from the vertical master; the
released cut3m and hook are the v3 ones, rendered natively with `RealmsCut3m` and `RealmsHook` as in `realms-render.sh`.

realms-mux encodes H.264 yuv420p, TV range, BT.709, CRF 18 preset slow, AAC 320 kbps 48 kHz, faststart, with
`release.gainDb` (+1.3 dB) and the hook's own `gainDb` (+1.3 dB more). The cut3m and hook pictures fade back into frame one;
only their sound fades (2 s and 1.5 s). The Short fades picture and sound to the night colour.

## Check

```
npm run realms:qc -- 004 <the five files>
```

The released files are the copies kept in the project folder (that storage writes a content-credentials (C2PA) block
into each MP4 and WAV, so their checksums differ from the files first written by realms-mux). The reports in `../qc/` were run on these exact files.
