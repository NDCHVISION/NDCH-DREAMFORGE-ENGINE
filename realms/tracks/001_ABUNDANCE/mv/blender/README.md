# REALMS 001 · ABUNDANCE: the Blender film

Plan: `PLAN.md`. State: world and five look stills built (Dec 28, 2026). Shots not animated or rendered yet.

| File | Does |
| --- | --- |
| `fetch.py`, `sky2.py` | CC0 Poly Haven scans and photographed skies |
| `gh.py` | glasshouse, gallery, stair, beds, terraces, track, valley, sunflowers: `gh.blend` |
| `mkhuman.py`, `prepk.py`, `keeper.py`, `ext.py` | the keeper from 002 and shared helpers: `ghk.blend` |
| `look.py`, `comp2.py` | the five key frames; haze, light shafts, rain, bloom, AgX, grain |

Order: `fetch.py`, `sky2.py`, `mkhuman.py` (needs MPFB 2), `gh.py`, `prepk.py`, `look.py`, `comp2.py`.
Mixamo clips are not here. `keeper.py` reads them from outside the repo.

Learned: Blender 5.3 writes each pass as its own EXR part, so read every part or depth looks missing. The gallery rail
sits between any camera across the dome and him: film him along the gallery, never across it.
