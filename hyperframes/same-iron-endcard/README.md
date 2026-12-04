# HyperFrames: SAME IRON end card (031, engine NDCH_037)

The express render's burned-in end title was faint over the bright furnace, so this composition adds
an end scene on top of the finished reel: a scrim that darkens the top half (and hides the old title),
then "031 / SAME IRON / gold rule / YOU ARE THE HAND" in Cormorant, and the reel's last frame held 2 s
(easing in 3%) so the closing line is on screen for about 2 s. Everything clears by 50.4 s, so the
last frames are the furnace glow alone and the loop into the opening pour stays clean.

- `hyperframes check`: passes with no contrast or safe-zone warnings (title sized to clear the
  TikTok and Shorts edges).
- Render: `npx hyperframes render -q delivery --crf 16` (about 4.5 min on the cloud container, software GL).
- Audio is assembled outside HyperFrames: the reel's own mix to 48.5 s, then the same Suno take
  (chosen.mp3) continued from 85.0 s with a 0.5 s crossfade, gain-matched (+0.13 dB), then
  `scripts/master-final.sh` and `scripts/loop-check.ts --strict`.
- Result: 50.4 s, 1080x1920, 11.9 Mbps, -14.0 LUFS, true peak -3.8 dBTP, loop seam PASS.
  The finished file was delivered in chat (this session cannot upload release assets); add it to the
  `express-NDCH_037_SAME_IRON` release as `NDCH_037_SAME_IRON_FINAL_endcard.mp4` when convenient.

## Assets not committed (large)
Put these in `assets/` before rendering:
- `same_iron.mp4`: the released `NDCH_037_SAME_IRON_FINAL.mp4`
- `last_frame.png`: `ffmpeg -sseof -0.15 -i assets/same_iron.mp4 -update 1 -q:v 1 assets/last_frame.png`

## Reuse for other reels
Swap the number, title, closing line and the two assets; set the reel's length in `data-start`/`data-duration`.
An end card that every express reel gets automatically would be the next step.
