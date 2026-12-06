# THE ASCENT motion reel (art post, 9:16)

A 21.5 s reel (v4) made from the five approved ASCENT slides (`assets/artifacts/005_ASCENT_slide_01..05_*.png`, 1080x1350, finished in ChatGPT with the official emblem composited in) The approved art is never redrawn: the only generated motion is the two figures (see Figures below). Built the same way as `art/resonance/`.

| Layer | How |
| --- | --- |
| Depth | Depth Anything V2 Small (Apache-2.0, ONNX, `onnx-community/depth-anything-v2-small`), one map per 9:16 plate at 518x924, scaled to 1080x1920: 2.5D parallax. Each slide's lettering is held rigid (depth flattened under the text box). |
| Framing (v2) | v1 cropped each 4:5 slide to fill 9:16 and lost 20-30% of its width (the emblem on 01, 03, 04; the operator on 03). v2 extends every slide to 9:16 by masked outpainting (free-gen engine `image-outpaint`, release `free-ascent-outpaint`, picks 01 t2, 02 t2, 03 t2, 04 t1, 05 t1) and `composite.py` puts the approved slide back over rows 285-1635 pixel-exact, feathering only its outer 64 px into the outpaint. The plates are in `plates/`. `framing.py` replays the camera against `framing.json` (DIRECTION rule 6) before every render. |
| Camera room (v3) | v2's plates were exactly frame-sized, so the camera could barely move: SUMMIT and CROWN measured 92-100% still frames (median optical flow under 0.3 px/frame). v3 outpaints each 9:16 plate again by about 7.5% on every side (release `free-ascent-margin`) and `composite_margin.py` puts the 9:16 plate back pixel-exact, giving 1242x2208 plates in `plates/margin/`. Each slide gets a real move: CARRY climbs with him, PRESSURE pushes in on the core, FIRE rises from the basin up the gold, SUMMIT pulls back from the climber to the whole range, CROWN tracks him out into the open. Measured median motion 0.3-2.0 px/frame, 0% still frames. `framing.py` also checks the camera never leaves the plate. |
| Motion | 01 CARRY footfalls light the gold seams on each beat; 02 PRESSURE the masses bear in on each beat and the core glows; 03 FIRE embers off the basin, heat shimmer, then a pan to the operator; 04 SUMMIT a pull-back from the climber, cloud banks and a light sweep up the strata; 05 CROWN the light opens from the upper right. |
| Figures (v4) | v3 moved the camera but the people stayed frozen. v4 brings in two Runway gen4_turbo image-to-video clips made from the slides themselves (`ai/clips.json`, workflow `art-ai.yml`, 50 credits): CARRY's man climbs step by step with the stone settling on his shoulders, and CROWN's man walks past the gold arch toward the light. `figure_frame()` in `render.py` stabilises each clip (Runway drifted the camera about 40 px over 5 s even when told to lock it), colour-matches it to the slide, and blends in only the pixels that changed, inside the figure's zone, never over the line or the emblem, fading before the slide edge. CROWN plays at 0.62x so he is still mid-stride, fully in frame, when the slide ends. Clips: `ai/clips/ART_ASCENT_clip01.mp4`, `ai/clips/ART_ASCENT_clip05.mp4`. |
| Sound | Iron Center (library take, never used on a post). v3 edits the bed so each slide opens on one of its hits (every 8 beats from 10.54 s) and keeps 6 beats (3.91 s) of it, with 20 ms crossfades just before each hit, so the reel is 21.5 s and a hit still lands on every cut and on the end card. Sub impacts reinforce each cut, soft footfalls under CARRY, low pulses under PRESSURE. |
| Voice | House narrator via the VO lines workflow (release `vo-ascent`): the line set in each slide, the bed ducked under it. No caption overlays: the lines are in the art. |
| Transitions | 01 to 02 the camera drops with the weight and the press lands in a shake; 02 to 03 the press closes to a seam of gold and FIRE opens out of it; 03 to 04 the heat carries the eye up into the sky over the mountain; 04 to 05 a cloud bank rolls across the lens and covers the switch, so the two lines never overlap; 05 to end the light floods in and the official emblem lands with the title; the end dissolves into the opening frame for the loop. |

## Run

From a working folder holding `plate01.png`..`plate05.png` (from `plates/margin/`, rebuilt with `composite.py` then `composite_margin.py`), `pdepth01.npy`..`pdepth05.npy` (Depth Anything V2 Small on each plate at 518x924, scaled to 1242x2208), `music.mp3` (`library__iron-center.mp3` from the `suno-archive` release) and `vo/0*.wav` (release `vo-ascent`):

```
python3 audio.py
ffmpeg -i audio_raw.wav -af "acompressor=threshold=-20dB:ratio=2.5:attack=8:release=180:makeup=2,alimiter=limit=0.82:attack=3:release=60,loudnorm=I=-14:TP=-1.5:LRA=11" -ar 48000 audio_final.wav
python3 framing.py                                       # must PASS before rendering
python3 stills.py x 0.0 5.3 10.3 15.6 21.0 26.1 27.9   # contact sheet (sheet.jpg) before the full render
python3 render.py out.mp4                                # about 2 min on 2 CPU cores
```

v4: 1080x1920, 30 fps, 21.5 s, -14.4 LUFS, -1.5 dBTP, framing PASS, 0% still frames on every slide. Committed upload file: `art/ascent/render/Make_The_Weight_Part_Of_Your_Strength_NDCH_Ascent_9x16_v4.mp4`, H.264 CRF 18 at about 16.8 Mbps (45.1 MB). v1 (cropped), v2 (near-static camera) and v3 (frozen figures) were replaced.
