# 037 MAYBE, version 24: the stallion's third ear

Dec 27, 2026. Render 23 (release `express-NDCH_043_MAYBE`, `NDCH_043_MAYBE_FINAL.mp4`) showed three ears on the rearing stallion
from about 0:19.7 to 0:22.3: a third, orange one slides out from behind the forelock as he turns his head. No Gemini round caught it.

- `ear_fix.py`: traced on 15 keyframes, replaced by a sky fitted to each frame; dark forelock hairs in front are kept. 65 frames changed.
- `splice.py`: puts those frames back into render 23. Sound copied untouched (-14.1 LUFS, peak -1.6 dB). 12.5 Mbps.
- `gate_v24.json`: release gate PASS.
- File to post: `037_MAYBE_ndch_reel_v24.mp4`. It is in the owner's Downloads folder (sent Dec 27, 2026); it is not on the release yet, because uploads from the cloud session are refused. Its sha256 is `0450af8f7ec870303e86572d764399ebeabefa4bf800c115db251d01d6e9937e`.

To run again: `ffmpeg -ss 17.5 -i 037_FINAL.mp4 -t 5 -fps_mode passthrough fr/%03d.png`, then both scripts.
Any new render of 037 brings the ear back, because the fault is in clip 3's source.
