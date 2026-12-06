# RESONANCE motion loop (art post, 9:16)

A 19 s loop made from the five approved RESONANCE slides (`assets/artifacts/003_RESONANCE_slide_01..05_*.png`) with no image or video generation: the approved art is never redrawn.

| Layer | How |
| --- | --- |
| Depth | Depth Anything V2 Small (Apache-2.0, ONNX, `onnx-community/depth-anything-v2-small`) gives a depth map per slide: 2.5D parallax camera moves and the fork masks. |
| Forks | Every struck fork's tines flex in antiphase (opening and closing), bending from the base, at a visible rate tied to its pitch (low forks sway, high forks shiver), with a glow, a ring burst off the tines and a wave across the ground that lights the gold veins. |
| Sound | The BEARING take `subterranean-chain` (unused, D drone) from 30.98 s; every strike is the CC0 fork recording (`assets/sound/`) re-tuned to D minor pentatonic, bigger fork = lower note; a low D impact under the opening strike; the end card's own low-D strike. |
| Voice | House narrator via the VO lines workflow, release `vo-resonance`; the bed ducks under each line. |
| Captions | Hub rule: Cormorant Garamond Bold 108 px, cream with one #E9C46A word, 6 px soft dark outline, bottom of the box 537 px up. |
| Transitions | 01 to 02 wave wash; 02 to 03 fast pan; 03 to 04 push through the far fork; 04 to 05 flare off the light shaft; 05 to end every fork rings, the emblem rises out of the glow; the end dissolves into the still opening frame. |

## Run

From a working folder holding `s01.png`..`s05.png` (the slides), `depth01.npy`..`depth05.npy` (Depth Anything V2 Small at 518x644, 1 = near), `music.mp3` (the BEARING take), `vo/0*.wav` (release `vo-resonance`) and `fork440.wav`:

```
python3 audio.py
ffmpeg -i audio_raw.wav -af "acompressor=threshold=-20dB:ratio=2.5:attack=8:release=180:makeup=2,alimiter=limit=0.82:attack=3:release=60,loudnorm=I=-14:TP=-1.5:LRA=11" -ar 48000 audio_v2.wav
python3 render.py out.mp4          # about 4.5 min on 2 CPU cores
```

The final (v6): 1080x1920, 30 fps, H.264 at about 17 Mbps, -14.3 LUFS, true peak -1.5 dBTP.
