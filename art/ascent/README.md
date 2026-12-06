# THE ASCENT motion reel (art post, 9:16)

A 28 s reel made from the five approved ASCENT slides (`assets/artifacts/005_ASCENT_slide_01..05_*.png`, 1080x1350, finished in ChatGPT with the official emblem composited in) with no image or video generation: the approved art is never redrawn. Built the same way as `art/resonance/`.

| Layer | How |
| --- | --- |
| Depth | Depth Anything V2 Small (Apache-2.0, ONNX, `onnx-community/depth-anything-v2-small`), one map per slide at 518x644, scaled to 1080x1350: 2.5D parallax. Each slide's lettering is held rigid (depth flattened under the text box). |
| Framing | Each 4:5 slide is scaled into a 1400x1920 plate with 170 px of extended headroom, so the set lines sit at 16-32% of the frame, clear of app chrome. Every camera path keeps the slide's line fully on screen while it is spoken. |
| Motion | 01 CARRY footfalls light the gold seams on each beat; 02 PRESSURE the masses bear in on each beat and the core glows; 03 FIRE embers off the basin, heat shimmer, then a pan to the operator; 04 SUMMIT a pull-back from the climber, cloud banks and a light sweep up the strata; 05 CROWN the light opens from the upper right. |
| Sound | Iron Center (library take, never used on a post) from its 10.54 s hit: one bar of 8 beats (5.215 s) per slide, so a hit lands on every cut and on the end card. Sub impacts reinforce each cut, soft footfalls under CARRY, low pulses under PRESSURE. |
| Voice | House narrator via the VO lines workflow (release `vo-ascent`): the line set in each slide, the bed ducked under it. No caption overlays: the lines are in the art. |
| Transitions | 01 to 02 the camera drops with the weight and the press lands in a shake; 02 to 03 the press closes to a seam of gold and FIRE opens out of it; 03 to 04 the heat carries the eye up into the sky over the mountain; 04 to 05 a cloud bank passes across the lens; 05 to end the light floods in and the official emblem lands with the title; the end dissolves into the opening frame for the loop. |

## Run

From a working folder holding `s01.png`..`s05.png` (the slides), `depth01.npy`..`depth05.npy` (see above), `music.mp3` (`library__iron-center.mp3` from the `suno-archive` release) and `vo/0*.wav` (release `vo-ascent`):

```
python3 audio.py
ffmpeg -i audio_raw.wav -af "acompressor=threshold=-20dB:ratio=2.5:attack=8:release=180:makeup=2,alimiter=limit=0.82:attack=3:release=60,loudnorm=I=-14:TP=-1.5:LRA=11" -ar 48000 audio_final.wav
python3 stills.py x 0.0 5.3 10.3 15.6 21.0 26.1 27.9   # contact sheet (sheet.jpg) before the full render
python3 render.py out.mp4                                # about 2.5 min on 2 CPU cores
```

v1: 1080x1920, 30 fps, H.264 CRF 17 at about 18.8 Mbps, 28.0 s, -14.4 LUFS, -1.5 dBTP. Committed upload file: `art/ascent/render/Make_The_Weight_Part_Of_Your_Strength_NDCH_Ascent_9x16_v1.mp4`, re-encoded to about 13.6 Mbps (CRF 19, max 13M) to stay under the hub's 50 MB rule (47.6 MB).
