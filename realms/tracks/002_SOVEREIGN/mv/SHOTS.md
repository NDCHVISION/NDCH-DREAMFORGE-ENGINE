# REALMS 002 · SOVEREIGN "I Am Sovereign": the calm night

Rebuild of 002 (the v2 render was rejected 2026-12-12). The 002B world (the lighthouse on the headland), told as the
calm night before 002B's storm, in the **photoreal** CIRCUIT engine of 001 and 003 (owner, Dec 13: "change the
character and increase the quality with our newer tools").

- Scene source: `freq/circuit/realms_002.src.html`; `run/build_scene.py` builds `realms_002.html` from it. The first
  cut was generated from 002B by `run/from_002B.py` (kept for the record, no longer run).
- Look: physically based materials (limewashed tower, granite, black-painted iron, brass, oak), image-based light from
  the night sky, moonlight as the key with soft shadows, ambient occlusion, depth of field on him, filmic night grade.
  Sky: real starfield and Milky Way, a bright moon low behind the headland (seen from the sea), moonlit cloud. Sea:
  Fresnel reflection of the sky, the moon's glitter path, the lamp's beams on the water, surf on the rocks.
- The keeper: the same man as 001 and 003 (Mixamo Alex, Caesar cut with a low fade and 360 waves), in an oxblood wool
  coat with long sleeves, charcoal trousers, brown boots (`run/keeper2_look.py`, from 003's `keeper3_look.py`).
  He faces the way he walks (the cel build had him turned round with the keeper rig). Winding the clockwork uses his
  rope-pull move; the clockwork case is waist high.
- Audio master: `run/master_audio.sh` (Core Reboot 7.83 Hz, -14.0 LUFS, peak -1.6 dBFS).
- Song: `songs/sovereign_e645755b_5m23.flac` (323.2 s). Sections: `sections.json`. Beats: `beats.json` (light librosa
  half-time map, ~68 BPM, downbeats fitted to sung line starts, mean error 0.63 s; not a full songmap).
- Release: Wed Dec 23 7:00 AM CT (Short 12 PM same day, cut3m Thu Dec 31, hook Thu Jan 7). See `posts/realms/002_SOVEREIGN.json`.

## Story beats

| Song | Time | Keeper | Weather / light |
| --- | --- | --- | --- |
| Intro | 0:00-0:21 | not yet in frame: in from the sea to the dark tower | calm, moon, lamp dark |
| Verse 1 | 0:21-0:58 | walks the cliff path with his hand lantern | calm |
| Pre-chorus | 0:58-1:15 | door, then up the spiral stair ("Breathe in, slow") | |
| Chorus 1 | 1:15-1:43 | rises through the hatch; **the lamp catches at 1:16** ("Hold the lamp and let it burn"); out on the gallery | first beams cross the headland |
| Verse 2 | 1:49-2:29 | back in, winds the clockwork, watches from the window | a squall builds (rain, no lightning) |
| Pre-chorus 2 | 2:31-2:43 | out through the gallery door ("Choose once more") | squall clearing |
| Chorus 2 | 2:45-3:13 | on the gallery as the ship passes safely in the beam | clear, moon back |
| Bridge | 3:14-3:54 | inside by the lens, still | |
| Build | 3:55-4:06 | walks round the lens | |
| Final chorus | 4:06-4:41 | out to the gallery; the lamp lifts; crane to the moon; ship rounds the point | flare |
| Outro | 4:44-end | wide on the whole headland, the light turning | |

He walks, climbs, winds and stands watch: no dancing, no soft poses.

## Cut

31 shots on the measured sections; transitions are fade, cont, wipe, flash, dip and flare (no lightning-strike cuts
on the calm night). The full list with times is the `SHOTS` array in the scene.

## Status

- [x] Scene built from 002B, retimed to 002, calm-night weather, ship path, lamp ignition, 31 shots
- [x] Converted to photoreal; the keeper in his 002 wardrobe
- [x] `qc_circuit.mjs realms_002.html` PASS (Q1 to Q6) with the keeper rig
- [x] Audio master
- [x] Review stills sent to the owner (Dec 14)
- [x] PC render (`RUN_RENDER.bat`, job 002, ss=2): Dec 14, 7.0 h, 7,752 frames, 62 Mbps master
- [x] Release checks on the master: -14.0 LUFS, peak -1.7 dBFS, 1080x1920 24 fps, 323.04 s. Two defects found by
      blackdetect and fixed in the scene: 0.5 s of black at 1:14.6 (the stair's last turn goes dark under the floor:
      the hatch shot now cuts in at 1:14.3) and 0.4 s at 4:07.3 (the final-chorus crane passed behind the lantern:
      redesigned, up at him on the gallery then up and out). Redrawn with `PATCH_002.bat` (patch mode in render_pc)
      and spliced, not a full re-render. Done Dec 14: frame counts match, splices seamless, blackdetect clean (only the
      opening fade and the planned dip at 2:25.5).
- [x] Cuts (`run/cuts.sh`): _vertical_youtube 16.2 Mbps -14.0 LUFS; _short 53.2 s -13.1; _cut3m 171.9 s -13.6; _hook 28.7 s -13.0; all peaks <= -1.6 dBFS
- [x] Covers in the REALMS template from the render (`run/covers.mjs`): assets/covers/REALMS_002_SOVEREIGN_photoreal_{vertical,horizontal}.jpg
- [x] ~~Gemini review, then schedule~~: **the Dec 14 render is rejected** (owner watched it, Dec 14, before upload)

### Owner review, Dec 14, and what changed

He caught, from the render: no hand on the crank lever; feet through the stair steps; a white stair on entering; at
the gallery a door that opens onto a solid wall he walks through, and an "invisible door". His order: make sure these
blatant errors never reach him again, hard-coded in GitHub for every future reel. Not one of them was caught by Q1-Q6.

| He saw | Cause | Fix |
|---|---|---|
| crank wound with no hand on it | the rope-pull clip, no IK; crank too low to reach | two-bone arm IK onto the knob; crank at chest height; he stands to its side; it turns only while held |
| feet through the steps | clip feet know nothing of the treads | per-frame lift table from the step and tread tops (moving max, then averaged: never pops) |
| white stair on entry | a flat glowing card in the doorway, a near-white wall, a 5x lantern a metre off, and the camera following him into the jamb | card removed, wall darkened, lantern 2.4 inside, door shot cuts on the beat at 61.8 s |
| door onto a solid wall | the parapet ran across the gallery doorway | gaps in the parapet and the low glazing bar |
| invisible door | an unlit dark slab that opened by itself as he neared | a glazed, iron-framed door with handles, on a curved track: it slides aside as his hand reaches it, and stays shut the second time until he pushes |
| walking through the tower door | hinged on the stair side, the open leaf stood in his turn | hinged on the far jamb; his left hand pushes it (the lantern is in his right) |
| (found by Q7) arms through mullions, a leg in the lens | window spot 0.25 m from the glass; he slid from the crank to the window through the lens | window spot r 1.85; he walks round |
| bare-looking torso | the oxblood coat shared his skin's hue under the warm lamp | slate wool coat; Alex's printed back lettering covered |

New gate checks (all scenes): Q7 bodies, Q8 contacts, Q9 doors, Q10 exposure, Q11 lens. `render_pc.mjs` and
`render_realms.mjs` refuse any scene without a current Q1-Q11 pass. CIRCUIT_QUALITY.md Q7-Q11, C2, P9, P10.

- [x] `qc_circuit.mjs realms_002.html` PASS (Q1 to Q11)
- [x] Review stills of every door, the crank, the stair and his side view: review/2026-12-14_fix_review_stills.jpg (sent to the owner)
- [x] Re-render on the PC (Dec 15): every fix present. The check of the render found the climb 1:04-1:06 black on the PC (mean luma 0.03): the darker wall and dimmer lantern overcorrected. Stair relit (lantern 4.2 inside, cold moonlight fill, wall 0xa0968a) and Q10 now fails any unreadably dark stretch (mean < 0.05 with 90% < 0.08, 1.5 s)
- [x] PATCH_002.bat (Dec 16): 0:59.5-1:18 redrawn (stair mean luma 20-25/255, was 8), spliced frame-exact into `..._vertical_youtube_final.mp4` (323.04 s, 7752 frames, 16.3 Mbps, -14.0 LUFS, -1.6 dBTP; seams checked; the only dark frames are the intended dips)
- [x] Short, cut3m, hook re-cut from the new master (none touch the stair): -13.1 / -13.6 / -13.0 LUFS, 16 Mbps
- [x] Covers: unchanged (neither shows the keeper, so the coat change does not touch them)
- [x] Scheduled on YouTube (Dec 15): full Wed Dec 23 7:00 AM CT (youtu.be/xKn9mAs9j_Q), Short 12 PM, cut3m Thu Dec 31, hook Thu Jan 7. The Gemini review was not run: a scheduled video is private, so Gemini cannot open the link; release rested on Q1-Q11 and the frame check of the PC render

### Owner review of the scheduled render (Dec 15): two of the same errors were still there

"his hand doesnt turn the lever" and "he doesnt open the door but just walks through a wall". Both were real, and both
had passed the gate, so the gate was wrong as well as the scene.

| Found | Cause | Fix |
|---|---|---|
| walks through a wall at the gallery door | the lantern glass was one full cylinder: the doorway was full of glass. Q5 passed because the scene's own barrier list said there was an opening | glass split at the doorway; **new check Q12** tests the real geometry 12 times a second (hips, chest, head against every mesh, glass included) |
| no hand on the handle at the gallery door | the line that reaches for the handle sat inside a `//` comment | moved out; `build_scene.py` now fails any comment that holds code (P11) |
| hand beside the crank, not on it | Q8 allowed 10 cm; the scene posed him before it turned the crank, so the hand went to last frame's knob; the crank turned faster than the hand | grip tolerance 5 cm; crank set before the hand; one turn every 2.6 s; he stands 6 cm further back so the elbow stays out of the case |
| (found by Q12) rose through a solid lantern floor; floated up to 26 cm over the treads and the path; stood on nothing at the door (a 29 cm gap between the top step and the plinth, and the plinth's position sat in a comment) | the lift raised the whole body by the deepest foot; no stairwell opening; plinth too narrow | stairwell opening; body lifted by the stance foot, the other foot stepped up by leg IK; climb move locked to the treads at r 1.2 (P12); the cut at 1:08.8 jumps him a turn and a half up so the climb runs at a real pace; plinth widened |
| (found by Q12) his walk round the lens at 3:56 crossed the stairwell opening | the bridge walk ran at r 1.58 | runs at r 1.8, outside the opening; the walk_round camera re-aimed |

- [x] `qc_circuit.mjs realms_002.html` PASS (Q1 to Q12, Dec 16)
- [ ] Full re-render on the PC, then re-cut, re-upload the four YouTube videos with the same titles and times, and remove the four scheduled from the flawed render (owner's OK first)

## Dec 22: the Dec 16 render, checked before the re-upload

Held back. Two faults were still in the finished file (and in the hook):

| Fault | Cause | Fix |
| --- | --- | --- |
| his legs and the rail posts showed through the solid parapet (1:20 to 1:24, 0:05 to 0:09 of the hook) | the ambient occlusion pass drew only front faces, so the inside of the parapet was missing from its depth and the shading of what stood behind was painted onto the wood | `gtao.normalMaterial.side = DoubleSide`. `realms_001.src.html` and `realms_003.src.html` build the pass the same way and have not been checked for it |
| his hand hung open with the crank handle through his wrist (2:01 to 2:15) | Q8 measured the wrist bone against the knob, and passed | a round knob; the palm goes over it and the fingers close (`closeHand`); new contact "crank knuckles" checks the knuckles against the knob; the crank has an axle to the case |
| a hard vertical edge in the cloud (0:14) | the cloud noise is laid out by azimuth and did not meet itself where the angle wraps | `fbmAz` fades it into the pattern on the other side of the join |
| the lamp's spot burned the hillside and the cliff to a flat white patch (4:32, 5:16) | beam spot intensity 60000 | 13000: the light now picks out the trees and the path |

- [x] `qc_circuit.mjs realms_002.html` PASS (Q1 to Q12, Dec 22)
- [ ] full redraw on the PC, new cuts, Gemini review, upload and schedule
- YouTube, Dec 22: the full song (`xKn9mAs9j_Q`) and the Short (`f7cdYb5gbj8`) from the earlier render are set to private. The cut3m (`WUe9UfNgGZA`, Dec 31) and hook (`fX_UuhqZ9xk`, Jan 7) are still scheduled and are to be replaced.
