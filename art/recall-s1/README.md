# THE RECALL, Season 1: motion reel (9:16)

A 50.4 s reel (v5) from the ten approved RECALL S1 slides (`assets/artifacts/007_THE_RECALL_S1_slide_01..10_*.png`). Built entirely free: no Runway or Suno credits. The approved art is never redrawn.

| Layer | How |
| --- | --- |
| Plates | Each 4:5 slide extended to a 1242x2208 plate (the 9:16 frame plus ~7.5% extra on every side) in one outpaint pass on the free lane (`image-outpaint`, slide at 87% width, sides too; release `free-recall-s1-plates`, picks in `outpaint/picks.json`). `composite_recall.py` puts the slide back pixel-exact at plate cols 81-1161, rows 429-1779, feathers only its top and bottom edges, and inpaints the letters the outpaint smeared into the side margins. |
| Depth | Depth Anything V2 Small (Apache-2.0, ONNX), `depth.py`. The header band and the line + wordmark band are flattened so the lettering stays rigid. |
| Camera | One move per slide (`CAM` in `render.py`): THRESHOLD tilts up the thread off the floor, CLIMB rises with him, PRICE pushes on the scale, CALABASH sinks with the weight, WRONG TURN pulls back, PLUMB is dead still, STORM shakes then steadies when he holds, WEB pulls back as it is laid, DAWN and TURN push toward the light. Zoom never passes 1.035 so the line and the wordmark stay whole. |
| Life | Light runs up the thread on every climbing slide (it holds still on PLUMB); the gold swells with the counting figure; gold dust drifts; THE STORM's obsidian shards whip round him and thin out as he holds the thread, never crossing the line; THE WEB is laid spoke by spoke, clockwise from straight up, over "One thread. Then the next. Then the whole sky.", then breathes once; dawn rays grow through the doors on 09-10. |
| Transitions | 1>2 and 2>3 whip up the thread (the next slide stacked above); 3>4 a flash off the scale; 4>5 a whip down with the weight; 5>6 a held breath (dip to black); 6>7 the stillness shatters into the storm; 7>8 the storm's spin winds down into the web; 8>9 match cut hub to hub; 9>10 through the door into the light; 10>end dawn floods, the emblem and THE RECALL / SEASON 1 land on the final chord; the end dissolves into the opening frame (loop seam mean diff 1.4/255). |
| Sound | Bed (v4): Anansesem (The Recall), the reel's own Suno instrumental, chosen by the creator (`reels/recall-s1/music/ANANSESEM_chosen.wav`, prompt in `ANANSESEM_suno.md`): an Akan storyteller's piece in Bb major, 12/8 at 92.3 beats a minute. Entered at 1.30 s so its first beat lands at 0.19 s; its opening is joined on a beat (28.80 s) to its own ending (178.47 s) so the outro's resolving note (189.17 s) lands on the end card. Narrator: six of the lines (release `vo-recall-s1`), the bed ducked 7 dB under each. Synthesised design: sub thump on every cut, whooshes on the whips, a shatter and storm wind that falls away when he holds, a glass tick in Bb major per web strand. v1-v3 used Four Notes, Four Phases (026 INVENTORY). |
| Figures (v3) | Wan 2.2 image-to-video on the free lane (release `free-recall-s1-figures`, prompts approved by the creator Dec 7) from crops of the slides above the line (`ai/crops.json`). `figure()` in `render.py` colour-matches each clip and blends it in only where it differs from its own first frame, feathered to the crop edge, never over the header. Kept: CLIMB take 1 (he reaches up the thread, eight legs held in every frame checked; `ai/clips/WAN_RECALL_02_the_climb_take1.mp4`) and STORM take 1 (the shards whirl round him, he never moves, the storm calms as he holds; replaces the code shards; `ai/clips/WAN_RECALL_07_the_storm_take1.mp4`). v5 adds the gentler retries (release `free-recall-s1-figures2`, prompts shown to the creator first): CALABASH take 2 (he grips, the calabash shifts; played at 0.75x so the slide ends before frame 56, where feelers start to grow; `ai/clips/WAN_RECALL_04_the_calabash_take2_retry.mp4`) and TURN take 1 (his legs settle in the dawn light; played at 0.8x, ending before he starts to turn off-model; `ai/clips/WAN_RECALL_10_the_turn_take1_retry.mp4`). First-round CALABASH and TURN takes were rejected (the calabash melted into his body; he turned into an off-model face). |
| Timing | `timeline.py`: each slide runs from its cut to its line's end plus a breath, rounded up to whole beats of the music, so every cut lands on the beat. v5 voices all ten lines again (the creator wants every line read). |

## Run

From a working folder holding `plates/` (this folder's), `ai/crops.json`, `ai/*_crop.png`, the kept clips copied to `ai/02_the_climb.mp4`, `ai/04_the_calabash.mp4`, `ai/07_the_storm.mp4` and `ai/10_the_turn.mp4` (from `ai/clips/`), `vo/*.wav` (release `vo-recall-s1`) and `anansesem.wav` (`reels/recall-s1/music/ANANSESEM_chosen.wav`):

```
python3 depth.py                                   # plates/pdepth01..10.npy
python3 timeline.py                                # timeline.json
python3 audio.py
ffmpeg -i audio_raw.wav -af "acompressor=threshold=-20dB:ratio=2.5:attack=8:release=180:makeup=2,alimiter=limit=0.82:attack=3:release=60,loudnorm=I=-14:TP=-2.5:LRA=11,alimiter=limit=0.69:attack=1:release=40:level=false" -ar 48000 -c:a pcm_s16le audio_final.wav
python3 render.py --stills 0 5 9 13 17 22 26 31 37 42 45.5   # contact sheet first
python3 render.py out.mp4                          # about 2.5 min on 2 cores
```

v5: 1080x1920, 30 fps, 50.4 s, H.264 CRF 17, -14.5 LUFS, -3.0 dBTP (measured on the AAC), loop seam 1.3/255. Upload file: `render/All_The_Stories_Belonged_To_The_Sky_NDCH_The_Recall_S1_9x16_v5.mp4`. v4 (43.9 s, four lines unvoiced, CALABASH and TURN still) replaced.
v1 showed the outpaint's bright sky at the top of DAWN and loud web arcs under WEB; both are graded down in v2.

