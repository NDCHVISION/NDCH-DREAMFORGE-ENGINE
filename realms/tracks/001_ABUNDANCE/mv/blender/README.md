# REALMS 001 · ABUNDANCE: the Blender film

Plan: `PLAN.md`. State: world and five look stills built, three Gemini look rounds done (Dec 28, 2026; `reviews/REALMS_001_BLENDER/look-rounds-1-to-3.md`). "Open the door" (3:35.6 to 3:44.0) is finished; the other shots are not animated yet.

| File | Does |
| --- | --- |
| `fetch.py`, `sky2.py` | CC0 Poly Haven scans and photographed skies |
| `gh.py` | glasshouse, gallery, stair, beds, terraces, track, valley, sunflowers: `gh.blend` |
| `mkhuman.py`, `prepk.py`, `keeper.py`, `ext.py` | the keeper from 002 and shared helpers: `ghk.blend` |
| `look.py`, `comp2.py` | the five key frames; haze, light shafts, rain, bloom, AgX, grain |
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

Hard rules for the film module:
- Feet use `gh.walk(x,y)`, which knows the paving and every step. Never `gh.ground()`, or he wades through the stairs.
- The lantern hangs from the fist. To clear the coat, swing the arm (`look.swing`), never shift the lantern.
- Built things sit on or in the floor with no gap. Look at the base of every bed, step and wall at full size.
- Flowers seen against the sun are lit by it from behind; keep the sky fill low.
