# 036 SOUNDING (engine NDCH_042): production plan

Seed: `reels/express/drafts/NDCH_042_SOUNDING.json` (script, transitions, Suno prompt, sound events). This plan changes **how the light rings are made** and rewrites the still and motion prompts to match. Nothing in the script changes. **Status: prompts below await the owner's approval. No clip has been generated.**

## Research (DIRECTION rule 35, done before the prompts)

- Human echolocation is real and documented. A small number of blind people navigate by tongue clicks and the returning echoes, well enough to hike, mountain bike and play basketball. In fMRI, two expert echolocators processed their echoes in the **visual** cortex, not the auditory cortex (Thaler, Arnott and Goodale, PLoS One 2011). So "sound becomes sight" is close to literal: the reel's central image is grounded, and the pivot line ("They make a sound, and the walls answer") is accurate.
- Location tag (Hang Son Doong) checks out: in 1990 a local man sheltering from a storm found its entrance by the wind and the sound of a river far below, and did not go in.
- Optional extra line, description only (keeps the narration length): "People who navigate by sound process the echoes in the part of the brain built for sight."

## The change: rings are drawn in code, not generated

The seed's main risk ("Runway may turn thin rings into a glowing room") is removed. AI makes the scenes **dim, with no rings and no light source**; `scripts/sound_rings.py` adds every ring afterwards:

- Depth Anything V2 (small, CPU) gives each frame a depth map. A sound travels out in 3D from the source (raised to head height), and a thin band of gold `#C6A94F` with bone `#F5F2EB` glints lights only the rock at the wavefront, shaded by how each surface faces the sound. It leaves a short afterglow, and everything else stays near-black (never full black).
- The floor uses an analytic ground plane, because depth models read wet, mirror-like floors as flat. That keeps floor rings true expanding ellipses that then climb the walls.
- Rings fire on exact frames, so each one lands on its click or footstep in the sound design. The crimson ring at the drop (clip 3) is a mask on one event.
- Proven 2026-12-16 on a free FLUX plate (`free-ndch-042-sounding-plates`, take 2): `ring_test_contact_sheet.jpg`. 5 s at 1080x1920 renders in 44 s.

Still to build for moving shots: per-frame depth on the clip (about 0.3 s a frame on CPU) and tracking the source point to the woman's mouth (clip 1) or feet (clips 3 to 5). The rings on her face in clip 1 use the same depth method.

## Production route (recommended: B)

| Route | Stills | Motion | Spend |
| --- | --- | --- | --- |
| A, all free | FLUX free lane | Wan 2.2 free lane (5 s, 16 fps, slowed and interpolated as on ANECHOIC) | 0 credits. ZeroGPU quota allows about 1 to 2 takes a day, so slower |
| **B, hybrid (as ANECHOIC)** | FLUX free lane, face still in ChatGPT if FLUX drifts | Wan for clips 2, 3, 4 (no face); Runway gen4.5 for clips 1 and 5 (face and the long walk) | About 180 credits (15 s of Runway) |
| C, all Runway | Runway stills | Runway for all 5 clips | About 640 credits (seed estimate) |

Rings cost nothing on every route.

## Still prompts (for approval)

Character, same in every shot: one woman in her thirties, racially ambiguous with light-brown skin, real skin texture with visible pores, close-cropped dark hair, a dark olive field jacket with the collar up. Hands never in frame. No lamp or anything that gives light.

- **master**: free plate `sounding_cave_master_take2` (vast wet cave, pool, columns, far chamber). Reused as the reference world.
- **1 (hook, face)**: Extreme close-up in near-total darkness of the woman above, her face in the upper third, just readable in very faint, even, dim light, lips slightly parted as if about to click her tongue, eyes open and steady, the collar of the olive jacket at the bottom edge, black wet rock close behind her. No light source in frame, no glow. Photoreal 35 mm film still, shallow depth of field, fine grain. No lettering.
- **2 (build, wide)**: The cave of @master from higher and further back, immense and almost black; the woman very small and motionless on the wet floor near the bottom third, faint dust hanging in the dark. Very dim even light, no light source. Photoreal, fine grain. One woman only. No lettering.
- **3 (pivot, ankle height)**: Low view at ankle height behind the woman, boots and lower legs only, stepping across the wet black floor of @master toward mineral columns, a still black pool and a ledge that drops into darkness on the right. Very dim even light, no light source, no glow. Photoreal 35 mm film still, fine grain. No lettering.
- **4 (resolution, top-down)**: Top-down view from high above the floor of @master: the woman small near the top of the frame, walking forward into darkness across wet stone, puddles and scattered rock. Very dim even light, no light source. Photoreal, fine grain. One woman only. No lettering.
- **5 (close, from behind)**: Wide low view from behind the woman walking away across the cave of @master toward a thin, cold blue-grey crack of dawn light far ahead, the only light source in the shot; the chamber around her almost black. Photoreal, fine grain. One woman only, seen from behind. No lettering.

## Motion prompts (for approval)

Every motion prompt ends with: "The light stays dim and even. No glow, no rings, no light source appears. One woman only, no new people. Hands never in frame."

- **1**: Slow dolly push-in toward her face, already moving on the first frame. She clicks her tongue once, a small sharp movement of the lips and jaw, then holds still, eyes open and steady. Her face keeps its shape and features in every frame. (5 s source)
- **2**: Slow crane pull-back and rise, already moving on the first frame, easing out and settling wide; she stands completely still, small in the dark; dust drifts. Smooth, stable camera.
- **3**: Low tracking shot following behind her at ankle height: she shifts her weight back, then steps forward with slow, deliberate, grounded steps across the wet floor. Steady pace.
- **4**: Slow crane descent, easing in and coming to rest top-down: she walks forward steadily into the dark. Smooth, stable camera.
- **5**: Locked camera, no camera movement. She walks steadily away from the lens toward the thin crack of dawn far ahead. (10 s source, trimmed to 8 s)

## Ring events (code, synced to sound)

| Clip | Source | Rings |
| --- | --- | --- |
| 1 | her mouth | one click at about 0.5 s; the ring crosses her cheekbones and the rock behind, then widens past the frame edge into the iris-open transition |
| 2 | beside her | afterglow from the hook ring only, fading to near-black for the dip |
| 3 | each footfall | one ring per step, synced to the footstep sound event at 16 s; crimson on the ring that finds the ledge |
| 4 | her feet | every step leaves a ring that keeps spreading; the trail behind her glows, ahead stays black |
| 5 | her feet | each step's ring wider than the last; the final ring rolls back and washes over the lens (the loop light match) |

## Order of work after approval

1. Stills (free lane) and the owner's picks.
2. Clip 3 first (the hardest beat), with rings composited, then gemini-review on that clip alone.
3. Remaining clips, the Suno song (seed prompt), narration, express build, end card, gemini-review on the full cut, `release:gate`, then the post kit.

## Progress

- 2026-12-16: owner approved the hybrid route; end card changed to "MOVE. THEN SEE." (seed `end_card`).
- Stills on the free lane (`free-ndch-042-sounding-stills`): face take 1 (take 2 too glossy), wide take 1, ankle take 2 (used for clip 3), top-down needs a new take, dawn take 1 has bare legs (fix wardrobe on the Runway pass).
- Clip 3 (pivot): Wan 2.2 take 1 (`free-ndch-042-sounding-clip03-wan`), slowed 2x with motion interpolation to 24 fps (9.9 s), rings composited with `scripts/sound_rings.py` v2 (per-frame depth, person mask, mask above 0.3 for the hands, events on the four boot plants at 0.25, 4.75, 7.75 crimson, 9.6 s). Render: 5.5 min on 2 CPU cores. Next: gemini-review of clip 3, then clips 1 and 5 on Runway.

Command used for clip 3:

    python3 scripts/sound_rings.py clip03_base.mp4 ndch_036_sounding_clip03_rings_v1.mp4 --people --horizon 0.34 --mask-top 0.3 \
      --events 0.25:0.36:0.93::0.2,4.75:0.55:0.9::0.2,7.75:0.47:0.86:c:0.2,9.6:0.58:0.82::0.2
- 2026-12-16: the Runway pass (PR #538, run 49740561723) stopped at preflight: balance 5 credits, needs about 180. Nothing was spent. Clips 1 and 5 were made on the free lane instead with the same approved prompts.
- Clip 1: Wan take 1 of the retake (`free-ndch-042-sounding-clip01-r2`). The first takes showed her tongue out because the model read "clicks her tongue" literally; the retake asks for the lips to part slightly and close once, and the click lives in the sound and the ring. Ring: one event at 0.6 s from her mouth, `--horizon 1.0 --dark 0.2 --speed 2.4 --width 0.018 --decay 1.2` (faces sit close to the camera, so the band must be very thin and fast). Preset `clip01.mp4`, 5 s.
- Clip 5: Wan take 1 (`free-ndch-042-sounding-clips15-wan`), slowed 1.6x to 7.9 s. Rings on nine steps every 0.8 s from the boots; `--keep-light 0.85` keeps the dawn crack (new flag). Preset `clip05.mp4`.
- Still to make: clips 2 and 4 on Wan with rings, the Suno song, narration, then the express build, end card, gemini-review and release gate.
- 2026-12-16: clips 2 and 4 done; all five clips are presets now, every one from the free lane.
- Clip 2 (build): both Wan takes had a stray flying object enter after about 1 s, so clip 2 is a code camera move instead: an eased pull-back from 1.9x to 1x over 10 s on approved still 2, anchored at her feet, with the hook's ring afterglow (`--events=-1.2:0.5:0.9::1.0`, `--dark 0.08`) dying out over her. Preset `clip02.mp4`, 10 s.
- Clip 4 (resolution): Wan take 1 slowed 2x to 9.9 s. Ring sources follow her feet: the person mask is read at each step time (every 0.9 s) and the ring fires from the low end of the mask. Top-down, so no ground plane (`--horizon 1.0`). Preset `clip04.mp4`. From above her proportions read a little young; near-black darkness keeps her a silhouette.
- Next: the Suno song (seed prompt), narration, then the express build, end card MOVE. THEN SEE., gemini-review on the full cut, release gate and the post kit.
