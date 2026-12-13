# 034 ANECHOIC presets (free lane, no Runway spend)

Clips 2, 3 and 4 are Wan 2.2 I2V (release `free-ndch-040-anechoic-wan`) from approved
FLUX plates (release `free-ndch-040-anechoic-plates`, `reels/express/stills/approved/NDCH_040_clip0N.jpg`).
Each 5 s take slowed 0.5x with motion interpolation (16 to 24 fps), upscaled 480x832 to
720x1280 (lanczos, centre crop), padded to about 10 s. Prompts approved by the owner 2026-12-12.

- `clip02.mp4`: take 1. Him from behind walking the mesh walkway toward the gold lamp.
- `clip03.mp4`: take 2. The wedge mandala blooms outward from a pulsing red-gold core, the
  reel's strongest image (takes 1 and 3 broke the wedges at the bottom).
- `clip04.mp4`: take 2, played in reverse so the camera rises away from him on the platform
  (Wan pushed in instead of rising; reversed, it reads as the prompt asked).

Clips 1 and 5 (his face) are Runway gen4.5 from `reels/express/i2v/NDCH_040_ANECHOIC.json`.

## clip01.mp4 (2026-12-12, face match)

Free-lane Wan 2.2 i2v take 1 (release free-ndch-040-face-match) from `reels/express/stills/drafts/NDCH_040_clip01_face_match.jpg`: the approved clip 5 walkout still cropped to the face and relit in code with a cold phone glow from below and the warm background point, so the opening and the ending (and the loop seam) are the same man. Prompt approved by the creator. Only the first 3.8 s were used (the take raises a hand and opens his mouth after 4 s), slowed 1.4x with motion interpolation, and faded to black over the last 1.4 s so the glow dies into the dip transition:

`setpts=1.4*PTS,minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:vsbmc=1,scale=740:1280:flags=lanczos,crop=720:1280,fade=t=out:st=3.9:d=1.4:color=black,tpad=stop_mode=clone:stop_duration=0.15`
