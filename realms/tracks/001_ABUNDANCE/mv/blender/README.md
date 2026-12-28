# REALMS 001 · ABUNDANCE: the Blender film

Plan: `PLAN.md`. State: world and five look stills built, three Gemini look rounds done (Dec 28, 2026; `reviews/REALMS_001_BLENDER/look-rounds-1-to-3.md`). Shots not animated or rendered yet.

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

Hard rules for the film module:
- Feet use `gh.walk(x,y)`, which knows the paving and every step. Never `gh.ground()`, or he wades through the stairs.
- The lantern hangs from the fist. To clear the coat, swing the arm (`look.swing`), never shift the lantern.
- Built things sit on or in the floor with no gap. Look at the base of every bed, step and wall at full size.
- Flowers seen against the sun are lit by it from behind; keep the sky fill low.
