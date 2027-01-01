# THE RECALL, Season 2: motion reel (9:16)

A 64.05 s reel (v2) cut from the ten approved RECALL S2 slides (`assets/artifacts/009_THE_RECALL_S2_slide_*.png`, art in `../art/`). Code only: no Runway, Suno or video-generation credits, and the approved art is never redrawn.

| Layer | How |
| --- | --- |
| Plates | Each 1024x1536 slide art extended to a 1242x2208 plate in one outpaint pass on the free lane (branch `free-gen/recall-s2-plates`, release `free-recall-s2-plates`, take 1 of each). `composite.py` aligns the outpaint to the original with ORB + affine, puts the art back pixel-exact at (81,294) scaled to 1080x1620, and feathers the join over 48 px. Plates are in `plates/`. |
| Depth | Depth Anything V2 Small (Apache-2.0, ONNX), `depth.py`, writing `plates/pdepth01..10.npy` (not committed, 105 MB; regenerate). |
| Camera | One move per slide (`CAM` in `render.py`); TREE and FALL are framed so Anansi stays above the line band. |
| Life | GATHER: comets of light pour into the pot mouth. SEAL: glints run round the gold thread. CLIMB, FALL, WORDS: the pot swings from his body as a damped pendulum, sparks and bark debris on the falls. WITNESS: a focus pull onto Ntikuma (mask, not depth: the son sits at the same depth as the floor). CARRY: the thread pulses on the beat. SUMMIT: the sun swells behind the pot. LET GO: a shock ring, burst streaks and a flash on the hit. DAWN: trails of light run from the branch out to the villages. |
| Transitions | 1>2 zoom into the pot mouth on a white flash; 2>3 dip; 3>4 and 7>8 whip up (next slide stacked above, 200 px crossfade); 4>5 and 8>9 whip down; 5>6 thud to black; 6>7 focus blur; 9>10 the burst's light opens into dawn; 10>end card, which dissolves back into frame one (loop seam 1.66/255). |
| Type | `type_layer()`: header THE RECALL · numeral, the line at y 1440 in 52 px, words revealed in step with the narrator, NDCH mark at the right; end card THE RECALL / SEASON 2 / What are you still holding alone? with the emblem. No em dashes. |
| Sound | Anansesem (The Recall), shared with Season 1 (`reels/recall-s1/music/ANANSESEM_chosen.wav`), beat-locked (`timeline.py`: BEAT 0.65016 s, first beat 0.19 s). Narrator reads all ten lines (release `vo-recall-s2`, branch `vo/recall-s2`), bed ducked under each. `audio.py` adds thumps on cuts, a shimmer on I, whooshes on the whips, bark scrapes on IV, fall air and a landing thump on V, glass ticks in Bb on VII, a shatter with a 30 Hz boom on IX, wind on VIII and an end breath. |
| Finish | `lens()`: gold halation, a thin anamorphic streak off the hottest gold, fine shadow grain, deterministic so the loop holds. |

## Run

From a working folder holding `plates/` (this folder's), `vo/*.wav` (release `vo-recall-s2`), `anansesem.wav`, `da2s.onnx` and `lines.json` (`../lines.json`):

```
python3 depth.py
python3 timeline.py                                # timeline.json (committed copy here)
python3 audio.py                                   # audio_raw.wav
ffmpeg -i audio_raw.wav -af "acompressor=threshold=-20dB:ratio=2.5:attack=8:release=180:makeup=2,alimiter=limit=0.82:attack=3:release=60,loudnorm=I=-14:TP=-2.5:LRA=11,alimiter=limit=0.69:attack=1:release=40:level=false" -ar 48000 -c:a pcm_s16le audio_final.wav
python3 render.py out.mp4                          # about 7 min
```

v2: 1080x1920, 30 fps, 64.05 s, 1921 frames, H.264 CRF 18 (12.6 Mbps, 101 MB), -14.5 LUFS, -2.9 dBTP, loop seam 1.66/255. QC sheet: `qc_sheet_v2.jpg`.
Upload file: `What_Are_You_Still_Holding_Alone_NDCH_The_Recall_S2_9x16_v2.mp4`. It is over the 50 MB commit limit and belongs on release `recall-s2-reel-v2`, which this session could not create (release creation is blocked here); it was delivered in chat.

## v3 (Dec 8): the pot is its own piece

v2 swung the pot by bending the plate round it, so the bark and his legs near it stretched. `potrig.py` cuts the pot and its threads out of plates 04, 05 and 07 (GrabCut seeded with the pot's ellipse, strands found by top-hat inside the hang triangle) into `plates/potNN.png`, and rebuilds the bark behind it with LaMa (big-lama ONNX, Apache-2.0, `Carve/LaMa-ONNX` on Hugging Face) into `plates/cleanNN.png`. `render.py` plays the clean plate with the camera and parallax and turns only the sprite round its knot, with a soft contact shadow on the bark. Nothing else moves with the pot. Run `python3 potrig.py` after `depth.py` (it needs `lama_fp32.onnx` at the path in its header).
Upload file: `What_Are_You_Still_Holding_Alone_NDCH_The_Recall_S2_9x16_v3.mp4` (64.05 s, CRF 18, 99.9 MB, -14.5 LUFS, -2.9 dBTP, loop seam 1.66/255). v2 replaced.

## v4 (Dec 8): no ghost, sharper pot

v3 left part of the glowing rim on the clean plate (the clip ellipse was upright and missed the pot's tilt), so a faint second rim trailed the swing. `potrig.py` now clips with an ellipse fitted to each pot's own tilt (fitted to the core on IV and VII, where bark sticks to the pot), trims the pot's outline by 3 px so the baked bark shadow stays behind, and inpaints a wider hole. The sprite is resampled bicubic. FALL's bark chips are warm and motion-streaked instead of hard black ovals.
Upload file: `What_Are_You_Still_Holding_Alone_NDCH_The_Recall_S2_9x16_v4.mp4` (64.05 s, CRF 18, 99.4 MB, -14.5 LUFS, -2.9 dBTP, loop seam 1.66/255). v3 replaced.

## v6 (Dec 30): real motion on five slides

Five free Wan 2.2 clips (prompts in `CLIP_PROMPTS.md`, takes on release `free-recall-s2-motion`) play inside the plates through `clipplate.py`: the take is laid over the full-resolution plate only where it moves. Used: IV take 1, V take 1 (frames 6 to 12 only, run down, up and down again on "He fell. He climbed. He fell again."; later frames lose the pot), VII take 1, VIII take 2 (frames 26 to 38 bridged: a stray flame), IX take 1 (first 44 frames, slowed: later it reads as a campfire). Name cards moved below the line, off the pot. Audio is v5's, untouched. Put the takes in `clips_in/`.
Upload file: `What_Are_You_Still_Holding_Alone_NDCH_The_Recall_S2_9x16_v6.mp4` (60.27 s, 93 MB, -14.4 LUFS, -2.9 dBTP, loop seam 1.4/255). Not yet scored by Gemini.

## v7 (Dec 31): answers Gemini's 6.8 on v6

Fixed: frame one is a fast push already in motion; each fall drops the frame and jolts on the spoken "fell"; chapter numerals gone and the header sits on a darker band over bright shots; caption words arrive at full brightness; the name card waits 0.9 s so it does not crowd the hook. Foley (`foley.py`, synthesised, over the unchanged v5 mix): thread creaks, bark scrapes, two landings, a clay crack, night wind.
Checked and not true of the file: v6 already had a shatter and sub hit on the break, and whip joins.
Open: a new IV image with the pot tied in front of him, so a cold viewer sees why it blocks the climb. Voice untouched.

## v8 (Dec 31): the pot is tied in front of him (not used)

IV took a new picture (ChatGPT, owner approved; `plates/plate04_pot_raw.png`, extended to `plates/plate04_pot.png`): the pot is lashed to his front, between him and the trunk, so a cold viewer sees why it blocks the climb. Both free Wan takes of it were rejected (horns grow from his head after about 1 s, then he slides off the pot). Gemini (Neon): 5.5. It was right that he never fell, and the pot jumped from his front in IV to hanging behind him in V.

## v9 (Dec 31): he climbs, and he falls

- `tree.py`: IV and V are now one continuous scene in code. The approved picture is cut out of its plate and the trunk scrolls behind him. He climbs with an alternating gait (planted feet travel with the bark), slips, falls, catches, climbs, tumbles right over, catches low and goes at it again. The legs only bend from the hip out, so the anatomy cannot change, and the pot stays on his front throughout.
- VIII to IX: the pot falls alone down the tree for 0.8 s, cords trailing above it, before it breaks.
- The KWAKU ANANSI card leaves before "Then" arrives; the header sits on a darker band on I and II.
- `foley.py`: slips, rushing air and landings follow the clocks in `tree.py`.

Lessons: a figure on a still background never reads as falling, so the world has to move past him; and a prop tied in front in one shot must still be in front in the next.
Upload file: `What_Are_You_Still_Holding_Alone_NDCH_The_Recall_S2_9x16_v9.mp4` (60.27 s, 1808 frames, 13.3 Mbps, -14.3 LUFS, peak -2.3 dBFS, loop seam 1.47/255; three single flashes, never two within a second).
