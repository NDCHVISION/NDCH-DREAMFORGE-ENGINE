# REALMS 001 · ABUNDANCE: the Blender film

Plan: `PLAN.md`. State: world and five look stills built, three Gemini look rounds done (Dec 28, 2026; `reviews/REALMS_001_BLENDER/look-rounds-1-to-3.md`). "Open the door" (3:35.6 to 3:44.0) is finished; the other shots are not animated yet.

| File | Does |
| --- | --- |
| `fetch.py`, `sky2.py` | CC0 Poly Haven scans and photographed skies |
| `gh.py` | glasshouse, gallery, stair, beds, terraces, track, valley, sunflowers: `gh.blend` |
| `mkhuman.py`, `prepk.py`, `keeper.py`, `ext.py` | the keeper from 002 and shared helpers: `ghk.blend` |
| `look.py`, `comp2.py` | the five key frames; haze, light shafts, rain, bloom, AgX, grain |
| `gap.py` | the lantern against coat, trousers and boots on every frame; must print 0 overlaps (CIRCUIT_QUALITY M14) |
| `balance.py` | hips against boots through the shot; while he stands, the hips stay between the boots |
| `chk.py` | measures the lantern handle against his fist; must print 0.0 for every held shot |

Order: `fetch.py`, `sky2.py`, `mkhuman.py` (needs MPFB 2), `gh.py`, `prepk.py`, `look.py`, `comp2.py`.
Mixamo clips are not here. `keeper.py` reads them from outside the repo.

Learned: Blender 5.3 writes each pass as its own EXR part, so read every part or depth looks missing. The gallery rail
sits between any camera across the dome and him: film him along the gallery, never across it.

**The door shot:** `sky3.py`, then `door.py man` (him alone: walk, palm, coat, measurements), `door.py stage` (the set, with `up.py` detail), `render_door.sh` (resumable), `finish.py` (master and checks). `crop.py` renders one region at full size, `head.py` shows the cap from four sides, `peek.py` looks at finished frames while the render runs.

Learned on it:
- Pose him alone, never inside the full set (100 s against more than 9 minutes).
- The cloth solver popped when it met his legs. It now does weight and wind; `drape()` keeps the skirt outside legs and boots.
- Patterns on cloth are pinned to the rest shape, or they swim as he moves.
- Look at every close surface at full size before a long render. The cap cuff stood off his head and hinge straps crossed the glass; neither showed in small tests.
- Memory creeps up at 1080p. Restart the process every 4 frames, and run nothing beside it.
- Being in the fist is not enough. The lantern still brushed the coat at frames 78 to 81 because the skirt swung out to meet it. Ease the arm out for that stretch, then run `gap.py`.
- A standing idle clip can walk his hips out past his planted boots (19 cm here). The boots read 0.0 mm and every number passed, but he leaned like a falling man and the coat's open side showed. Run `balance.py`.
- Numbers do not replace looking. View the last second at full size as closely as the first before sending.

**The movement test (Dec 30):** `thumb.py` once, then `move.py man walk|stair|rope` (him alone, seconds to pose), `gap.py`, `through.py`, `mstage.py stage BEAT`, `render_move.sh` (resumable), `mfin.py` (clip). `head.py` shows his face. `pond.py` patches the set into `ghp.blend`: the pond, reeds and the deeper stair (18 degrees a tread, was 15). `pondlook.py rain|dusk` renders its stills.

- **The pond** (owner, Dec 30) lies beside the west track on his lantern side. Film it from the south-west water's edge, low, so the glasshouse fills the reflection: black and rain-pocked at the start, lit gold at the end.
- Known brushes left in the test, all on the side away from camera: coat against the lifted boot on 4 of 60 stair frames and 1 of 66 walk frames.

**Movement round 2 (Dec 30 to 31):** clips `heavy` (from the yt-freq set), `haul` and `upstairs` (Mixamo "Pulling A Rope", "Walking Up The Stairs"), kept outside the repo in `r3/`. Order: `gripsolve.py`, `handlook.py`, `move.py man BEAT`, `gap.py`, `rope_stair_check.py`, `mprev.py BEAT 0:200`.
- Hands: `keeper.fingers` used to turn joints on the bone's X axis, which is sideways on this rig. `keeper.hinge` finds the real one. **The finished door shot was made before this fix.**
- `sleeves.py`: sleeves cut about 20% slimmer, then creased by how far the elbow bends.
- Stair: lantern in the inside hand, outside hand on the rail. Rope: he faces so that it runs up to the dome.
- Still to do: `mstage.py` must take the new rope (`ropemesh.build`) and a camera in front of him, then the real-set render.

**Movement round 4 (Dec 31, after the owner's note):** rail hand reaches ahead so the arm opens; lantern held at shoulder height; hip bounce on the walk cut by 45%; the rope leaves the fist in a curve; stance steps once towards the bell; the coat is closed on the rope beat. `armcheck.py`: 0 frames on all three beats. Known: a boot brushes a step by 1 cm or less, the trailing boot still lifts, the coat is still broad over the thighs on the rope.

**Glasshouse pass (Dec 31, owner's go):** back foot lowered (`SP`), stance narrowed and knees over the toes on the rope (`STW`, `GT.KNEE`), elbow out over the rail (`RA`), cuffs cut straight (`sleeves.hem`), rope strands seen as tone (`ropemesh.groove`), edge lights follow him, cameras in front of him on the stair and the rope (`CS`, `CA`). Order: `move.py man BEAT`, `armcheck.py`, `stepcheck.py man`, `mstage.py stage BEAT`, `still.sh`, `render_move.sh`, `mfin.py`. About 35 s a frame on the rope, 30 on the stair, 70 to 105 on the walk, 6 samples, two cloud cores.

Hard rules for the film module:
- Feet use `gh.walk(x,y)`, which knows the paving and every step. Never `gh.ground()`, or he wades through the stairs.
- The lantern hangs from the fist. To clear the coat, swing the arm (`look.swing`), never shift the lantern.
- Built things sit on or in the floor with no gap. Look at the base of every bed, step and wall at full size.
- Flowers seen against the sun are lit by it from behind; keep the sky fill low.
