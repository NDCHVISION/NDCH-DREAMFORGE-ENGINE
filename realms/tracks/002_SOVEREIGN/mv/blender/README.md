# REALMS 002 · SOVEREIGN: the Blender film (Dec 23 to 25, 2026)

Replaces the three.js version, which did not pass Gemini on Dec 23 (average 5.3). 53 shots, 5:23, 1080x1920, 24 fps.
Rendered with Cycles on two CPU cores in the cloud workspace, not on the owner's PC (its memory is too small).

**State: second version finished Dec 28 and self-checked. Not released.** The Dec 25 version did not pass Gemini (5.8 to 6.8 on 1:15 to the end); 33 shots were rendered again for the walk, the stairs, the keeper at the rail, the ship and the beams. Gemini has not seen the new version yet. Both upload files are in the owner's chat.

| File | Does |
| --- | --- |
| `fetch.py`, `hd.py` | downloads the CC0 Poly Haven scans and textures |
| `sky.py`, `slim.py` | three photographed skies graded to moonlight |
| `ext.py` | headland, sea, tower, Fresnel lens, beams, cottage |
| `keeper.py` | the keeper: MPFB body, wool coat with a cloth sim, cap, boots, hand lantern |
| `sets.py` | stair, desk, clockwork (`python3 sets.py stair\|desk\|gear`) |
| `film.py` | the 53-shot list, cut to the lyrics; `prep`, `stills`, `render`, `list` |
| `gait.py`, `gt.py` | walk and climb with pinned boots; `gt.py <shot>` measures foot slide and sole gap in a stripped scene |
| `alive.py` | breath, weight shift, head turns, hands closed on the rail |
| `beamfix.py` | softer light shafts, applied when a shot loads |
| `comp.py`, `post.py` | haze, rain, bloom, AgX grade, grain; in-between frames (RIFE 4.9) |
| `assemble.py` | the film with its transitions and the audio master from `run/master_audio.sh` |
| `strip.py`, `qa.py` | consecutive-frame strips; flicker, freeze and brightness checks on the whole film |

Order: `ext.py`, `sets.py` x3, `film.py prep`, `final.sh`, `post.py` per shot, `assemble.py`, `qa.py`.
Paths point at `/home/claude/sov`; change `R` in `film.py` and `comp.py` to run elsewhere.

The motion clips are Mixamo and are **not here** (they stay in the yt-freq channel's files). `keeper.py` expects them as glTF.

## What this taught

- Generated in-between frames smear fast legs and spinning gears, and dim sparkling water and glass by 1 to 5 %, which
  flickers. Twelve shots render every frame; the rest render every second one.
- Measure shimmer by comparing odd and even frames (`qa.py` and the parity check), not by eye.
- Ground a walking figure from the real boot soles, not from bone positions.
- A rail or window bar across the man ruins the shot. Two angles were thrown out for it.
- Look through every gap in the scanned rock from every camera; a bare backing wall showed in two shots.

**Scheduled for Wed Jan 6, 2027 as REALMS 002 II.** The older render goes out first, Dec 30, as 002 (owner, Dec 28, 2026). Gemini scored it about 6.4. Faults, and what to fix first if it goes back in:
`reviews/REALMS_002_BLENDER/film-dec28-clips-1-to-4.md`.

## Weak points

- The keeper reads best from behind or at a distance. Up close his torso is a little stiff.
- No blinking, no lip movement; his face is never held in close-up on purpose.
- He is not the same model as in 001 and 003 (different coat, a knit cap).
- Rendered at 720x1280 and finished at 1080x1920.
- The ship has no bow wave or wake.
