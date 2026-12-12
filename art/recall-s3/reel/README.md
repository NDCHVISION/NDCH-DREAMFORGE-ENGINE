# THE RECALL, Season 3 (THE SIX): motion reel (9:16)

A 76.4 s reel cut from the ten approved RECALL S3 slides (`../art/`, lines `../lines.json` v3). Built on the Season 2 pipeline, with Wan 2.2 motion on seven beats.

| Layer | How |
| --- | --- |
| Plates | Each 1024x1536 master extended to a 1242x2208 plate by the free outpaint lane (branch `free-gen/recall-s3-plates`, release `free-recall-s3-plates`, take 1 of each). `composite.py` pulls any cold blue or daylight-bright outpaint back into the night palette, then puts the master back pixel-exact at (81,294) with a 48 px feather. Plates are in `plates/`. |
| Motion | Wan 2.2 I2V, 5 s, 2 takes per beat (branch `free-gen/recall-s3-clips`, release `free-recall-s3-clips`, prompts in `CLIP_PROMPTS.md`). Every take QC'd frame by frame and only the clean span used (`CLIPS` in `render.py`): III take 2 frames 0-34 (later he sits on the fish's lip), IV t2, V t2, VI t1 (he walks out, eight legs clean throughout), VII t1 frames 0-26 (the wings morph after), VIII t1 frames 0-40 (the gold then erupts over both), X t1. Spans are slowed with DIS optical-flow in-betweens, colour-matched to the master, and the master's own fine detail is put back wherever nothing moves. I, II and IX stay code-driven. |
| Depth | Depth Anything V2 Small (`depth.py`, `da2s.onnx`), `plates/pdepth*.npy` (not committed; regenerate). |
| Camera and life | NAMES: a glint lands on each son as the narrator counts them, with a glass tick in Bb. LOST: pull back, one faint light on him. CATCH: the frame falls from father to son and lands on the line's turn with a ring, a dust burst and a shake. LIGHT: push toward the light, breathing on the beat. MOON: pull back from the moon to the family. |
| Transitions | 1>2 breath out; 2>3, 4>5, 7>8 whip down; 3>4 the jaws: an iris snaps shut on the mouth, black, then miles away; 5>6 the river's last light flares white-gold into the cut; 6>7 and 9>10 whip up; 8>9 the landing flash settles into the light; 10>end card, which dissolves back into frame one. |
| Type | Header THE RECALL · numeral, the line at y 1440 in 52 px (a line too wide is set smaller, never off the edge), words revealed with the narrator; end card THE RECALL / SEASON 3 / Who caught you when you fell? No em dashes. |
| Sound | Anansesem (The Recall) bed, beat-locked (`timeline.py`); narrator release `vo-recall-s3` (branch `vo/recall-s3`), bed ducked under each line; `audio.py`: roll-call ticks, river roar and the gulp on III>IV, the river's rush, wingbeats, the fall and landing boom, the light's shimmer. |

## Run
From a working folder holding `plates/`, `clips/*.mp4` (release `free-recall-s3-clips`), `vo/*.wav` (release `vo-recall-s3`), `anansesem.wav` (`reels/recall-s1/music/ANANSESEM_chosen.wav`), `da2s.onnx` and `lines.json`:
```
python3 depth.py && python3 timeline.py && python3 audio.py
ffmpeg -i audio_raw.wav -af "acompressor=threshold=-20dB:ratio=2.5:attack=8:release=180:makeup=2,alimiter=limit=0.82:attack=3:release=60,loudnorm=I=-14:TP=-2.5:LRA=11,alimiter=limit=0.69:attack=1:release=40:level=false" -ar 48000 -c:a pcm_s16le audio_final.wav
python3 render.py out.mp4      # about 17 min on 2 cores
```
v1: 1080x1920, 30 fps, 76.4 s, H.264 CRF 18 (13.1 Mbps, 125 MB), -14.4 LUFS, -2.8 dBTP, loop seam 2.2/255. QC sheet `qc_sheet_v1.jpg`.
Upload file: `Who_Caught_You_When_You_Fell_NDCH_The_Recall_S3_9x16_v1.mp4` (over the 50 MB commit limit; delivered in chat).

## v2 (Dec 10): the review pass

Measured v1 frame to frame: the first 7 seconds were the stillest stretch of the whole reel (mean frame change 1.2 against 10 to 18 at the strongest beats), and the climax (VIII, "one son didn't move") had no visible fall: father and son sat still while the line played. Three changes:

1. **Cold open (1.4 s):** the reel now opens on the fish breaking the water at full speed (Wan take III, frames 8 to 32, real time), the camera rushing its jaws, then an iris snaps shut on the mouth with a deep gulp, black, and the story begins on "Anansi had six sons." First-second motion went from 1.2 to 15.9. The end card now dissolves into the cold open, so the loop still closes on frame one.
2. **The catch falls:** VIII holds tight on the father (the son's back just showing below) through "Anansi fell. One son didn't move," then the camera drops 1.2 s with gravity's ease-in and lands on the word "land" with the ring, the dust and a shake; the landing boom moved to the same word.
3. **Roll call you can see:** the glints now sit on the six sons' measured positions and are strong enough to read on a phone.

v2: 77.8 s, 14.3 Mbps, -14.2 LUFS, -2.9 dBTP, loop seam 2.7/255. File: `Who_Caught_You_When_You_Fell_NDCH_The_Recall_S3_9x16_v2.mp4`.

## v3 (Dec 11): the still scenes move

`scripts/motion_profile.py` (new; rule 35.6) found the dead stretches left in v2. v3 gives them a move: LOST pulls back harder with more parallax (dead spot gone), ROAD travels the strand from the sons back to the father with a bead of light running down it on every second beat, LIGHT walks with the family into the glow, MOON pulls back further from the moon to the family. Median second 1.5 (v1) to 2.3, first second 1.2 to 15.9. Same length (77.8 s), 14.4 Mbps, -14.2 LUFS, -2.9 dBTP, loop seam 2.7/255. File: `Who_Caught_You_When_You_Fell_NDCH_The_Recall_S3_9x16_v3.mp4`. Still to try next season: the roll call (I, 4-8 s) is the last stretch under 1.0, and the reel runs 14 s longer than S2.

## v4 (Dec 11)

Owner's notes on v3: the falcon's wings went odd at the end of VII, and "Who caught you when you fell?" sat on the moon slide when the end card already carries it.

1. **VII (TALONS):** the camera tilted from y0 260 to 120, which lifted the frame past the top of the Wan clip, so the moving wings were cut by a hard line against the still wings in the plate. Now a short lift and push (y0 260 to 225, zoom 1.04 to 1.09); the wings stay whole.
2. **X (MOON):** the on-screen line is the first sentence only ("So the Sky God hung it up for everyone: the moon."). The narrator's question is cut from the X take at 4.2 s and spoken over the end card, 0.9 s in, as the line fades in under SEASON 3. The card's question is set larger (52 px, was 38). The carousel's slide X is unchanged (`lines.json` is shared; the override is in `render.py`).

Checks: 77.8 s, 14.3 Mbps, -14.2 LUFS, -2.9 dBTP; motion_profile first second 15.9 vs median 2.2, PASS.
