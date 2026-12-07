# REALMS 002B · SOVEREIGN: full-song shot plan

The full-song picture lives in `freq/circuit/realms_002B.html` (`SHOTS`, `songShot`). Every time below is measured: the
song map (`songmap.json`) for the beats, and `sections.json` for where each sung section starts. The lens turns once
every 16 **measured** beats, so a beam passes on each bar for the whole song. The old fixed 78 BPM grid drifted about
3 beats off the bars by 5:00.

**Idea:** 002 looks at the tower from outside. 002B is the companion, **the view from inside the lamp room, looking
out** (DUET_ORDERS.md → Visual direction). Verses stay inside, where the water moves and the tower does not. Choruses go
out to the gallery under the sweeping beams. The bridge stays close on the lamp room. The final chorus is the approved
pilot, shots A and B.

| # | Shot | Starts | Into it | What we see |
| --- | --- | --- | --- | --- |
| 1 | approach | 0:00 | fade up from black (3.2 s) | Instrumental intro: low over the night sea, in toward the tower, beams sweeping |
| 2 | to_the_window | 0:47.6 (first line) | continuous | Sung intro: orbit and climb to the lantern, ending on him at the window |
| 3 | verse1_looking_out | 1:14.7 | beam wipe | Reverse angle: behind his shoulder, the sea through the glass (him in the right third) |
| 4 | prechorus1_walk | 1:50.3 | continuous (2.5 s blend) | He leaves the window and walks round the lens; the camera trails him |
| 5 | chorus1_gallery | 2:02.9 | beam wipe | Out on the gallery in profile, the camera orbiting outside the rail, beams over him |
| 6 | interlude1_wide | 2:41.9 | continuous | Instrumental: crane up and away, the tower small on the sea (no captions) |
| 7 | verse2_low | 3:18.6 | dip through dark | Back inside, low by the lens, him in the left third against the lit cloud |
| 8 | prechorus2_walk | 4:07.7 | continuous (2.5 s blend) | From above: he walks round the lens |
| 9 | chorus2_facing | 4:20.3 | beam wipe | Outside the rail: him in profile, the lit lens turning behind him. **The `_cut3m` opens here.** |
| 10 | interlude2_rise | 5:04.9 | continuous | Short instrumental: rise and pull away |
| 11 | bridge_lens | 5:12.1 | beam wipe | Close on the lens; he stands beyond it |
| 12 | bridge_keeper | 5:36.0 | bull's-eye flash | Low behind him: he faces the lit lens. **The `_short` opens here (6:05.2).** |
| 13 | bridge_pullback | 6:00.7 | dip through dark | Lens fills the frame, then the camera backs out through the glass, and he walks into shot A |
| A | shot A (approved) | 6:25.3 | continuous | From the gallery looking in; he walks round the lens and stops at the window |
| B | shot B (approved) | 6:37.6 | re-entry flare | Final chorus: crane up and out to the widest view |
| end | ending | 6:49.9 | continuous | B's crane settles a little wider, then holds still from 7:01.1 to the end (7:04.76) |

## Transitions

There are no default cuts. Each change is one of four, chosen for the moment:

- **Continuous:** one camera move carries over, and the two shots meet at rest (eased in and out). Where the camera
  has to change rigs, the view **direction** blends over 2.5 s. Blending the look-at point instead let a point far out
  at sea outweigh the near one, and the camera swung off him for about a second.
- **Beam wipe:** a beam crosses the lens. The grade lifts the light already in the frame (×1.7), never the blacks,
  peaking on the cut and gone within about 0.3 s. Used where a chorus or the bridge arrives.
- **Bull's-eye flash:** the same at 45%, inside the bridge.
- **Dip through dark:** down to 8% for about half a second either side of the cut. Used where a section turns inward
  (verse 2, the last bridge section).

## Lamp level

The lamp is dim in the intro (0.72), 0.9 in the verses, full in the choruses (1.12), 0.85 in the bridge, and 1.0 by
6:25.3. Each step eases over 2.4 s. From 6:25.3 on, the approved pilot's own curve takes over unchanged (the breath
down at 6:32.6 and the flare on the re-entry).

## The hero

The Soldier is locked (DUET_ORDERS.md → Hero) and always appears as the ink silhouette with the gold rim.

- His toes point −z at rotation 0. The scene assumed +z, so in the approved shot A he walked **backwards** round the
  lens and his "turn to the sea" turned him to face the lens. `faceY()` corrects this everywhere. Shot A's path and
  timing are unchanged; he now faces the way he walks and ends looking out to sea.
- On the gallery he looks out at a three-quarter angle. Face-on to the camera, the rim light picks out the helmet visor
  as two glowing "eyes", and the orders say no face is shown.
- He moves with purpose: he stands, or walks round the lens. No dancing and no soft poses.

## Render

- Preview (review only): whole song, 540×960 at 8 fps, about 5 minutes on two cores (0.18 s a frame).
- Plates (still to render, after review): 24 fps, picture only, both shapes, about 10,200 frames each, as
  `realm.json` names them.

  ```
  cd freq/circuit && ./setup.sh && (python3 -m http.server 8765 >/dev/null 2>&1 &)
  node render_realms.mjs realms_002B.html frames <dir> 1080 1920 24 start end    # 9:16
  node render_realms.mjs realms_002B.html frames <dir> 1920 1080 24 start end    # 16:9
  ```

  `start`/`end` now mean the whole song (0 to 424.76 s). The approved pilot window is `META.PILOT`: use
  `385.315 409.931` to render just that window.
