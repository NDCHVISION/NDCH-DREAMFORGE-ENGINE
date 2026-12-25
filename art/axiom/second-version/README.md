# AXIOM (023), second version: 35 s to 15 s

Rule 9 second version. No generation, no spend: original clips, original narration, the chosen Suno take.

**Why AXIOM.** Best reel on the Facebook page (254 lifetime views, read Dec 23, 2026; recent posts there get about 3 to 30), 2.7K on TikTok, 151 on YouTube. TikTok viewers left after about 2 s. In the first cut the opening 9 s are close to a still picture and the captions are small and dim.

**What changed**
- Opens on the line going crooked, in two strikes: 0.0 s and 2.0 s ("can appear wrong").
- The wire and bob are lifted off the hall, so line and room move separately. At 10.3 to 12.6 s the camera rolls: the line comes true and the hall is what leans. The seed asked for this; the first render never showed it.
- Four lines of the original narration, house captions, title inside the moving shot, the hall settles back into frame one for the loop.

**Checks (Dec 23, 2026):** 1080x1920, 24 fps, H.264 about 20 Mbps, -14.3 LUFS, -1.8 dBTP. Release gate PASS (`render/release_gate.json`). Hook frames: moving.
**Gemini review: NOT DONE.** The Gemini app has failed on every try (four by Dec 24: errors and one refusal; FRAMES failed the same evening). Not cleared for posting until it is reviewed or the owner waives it.

**Rebuild:** put the release `express-NDCH_029_AXIOM` stems and FINAL, plus `NDCH_029_AXIOM__unresolved-a-minor-1.mp3` (`suno-archive`), in `src/`; run `ffmpeg -i src/NDCH_029_AXIOM_FINAL.mp4 -ac 1 -ar 48000 src/vo.wav`, then `plate.py`, `sep.py`, `build.sh`. Needs opencv, cairocffi, scipy, soundfile, and the hub's Cormorant Garamond Bold installed.
