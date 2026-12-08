# 035 BACKWASH presets (free lane, no Runway spend)

Clips 2, 3 and 5 come from Wan 2.2 I2V on the free lane, each started from an approved
FLUX still (`reels/express/stills/approved/NDCH_041_clip0N.jpg`). Each 5 s take was
slowed 0.5x with motion interpolation (16 to 24 fps), upscaled 480x832 to 720x1280
(lanczos, centre crop), gamma 1.04 / saturation 0.92, and padded to 10 s.

- `clip02.mp4`: release `free-ndch-041-backwash-wan-2-3-5`, clip 2 take 1. A wave rises
  and wraps around both sides of the pier toward him while he stands still.
- `clip03.mp4`: the head-on collision. FLUX still `collide_side` take 3 (release
  `free-ndch-041-backwash-collision`, 4 framings x 3 takes; the other framings drew
  generic crashes), animated on Wan (release `free-ndch-041-backwash-collision-wan`,
  take 1: two walls of water meet, a jet erupts between them, both collapse into each
  other). Replaces the earlier plume (`free-ndch-041-backwash-wan-2-3-5` take 2), which
  showed a wave hitting the pier but not the collision the line describes.
- `clip05.mp4`: release `free-ndch-041-backwash-wan-5b`, take 3. Locked camera, him
  still at the end of the pier. Known flaw: Wan would not make the sea mirror-flat (two
  prompts, five takes); the half-speed slow-down calms it.

Clips 1 and 4 (his face) are Runway gen4.5 from `reels/express/i2v/NDCH_041_BACKWASH.json`.
