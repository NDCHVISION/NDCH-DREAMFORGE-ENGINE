# cinematic-director in DreamForge: NDCH rules

Read this before the upstream instructions. Where they differ, this file wins.

## What it installs or runs

- `scripts/fetch_upstream.mjs`: a `git clone` of the pinned commit in `SOURCE.md` (2 MB). Needs the user's yes the first time on a machine.

## NDCH rules

- **Plan against the song map.** Every shot list is built on `<track>/mv/songmap.json`: shots change on downbeats (`nearestDownbeat`), scenes change at measured section boundaries, and lyric beats come from the aligned lines. Never estimate a timestamp that the map already measures.
- **Runway and other generators: prompts go to the owner first.** Show the exact prompt for every clip and wait for a yes before anything is generated.
- **Camera follows `CAMERA.md`.** NDCH reels use the Gilded Cinematic look; each beat gets one camera move from its grammar table, in its Runway wording, and a reel holds the camera still in one clip at most.
- **Director style lenses:** use one only when the owner asks. Never copy a specific shot, scene or frame from a real film.
- **Engines:** for REALMS and FREQ, the shot list feeds `animate`, `anidoodle`, `huashu-art-motion` or `remotion-motion-graphics` (see `../ANIMATION_SKILLS.md`), not a generator, unless the owner asks for generated shots.
- **Coded inserts (option):** in any shot list (reels included), mark beats that could be a free coded insert from `code-3d-inserts` (exploded view, line tree, line steps). See `../code-3d-inserts/CREATIVE_USES.md`. For lit 3D world shots (fire, fog, night water, a summit, product light), mark them as `cpp-3d-styles` candidates from `../cpp-3d-styles/SHORTLIST.md`.
- **Show the owner the storyboard and look frames before building**, and the exact prompts before any generated clip.
- **Captions match the sung words exactly**, cream `#F5F2EB` at 4.5:1 or better with a soft dark shadow, never over a face or the key action. Lines the song map marks `interpolated` are checked by ear first.
- **Reels, TikTok and Facebook cuts open on the sung hook**, with movement in frame one; no opening title card. YouTube full versions keep the title card.
- **Brand:** NDCH black, gold and cream lead; the flat mark from `assets/brand/flat/` in the corner.
- **Casting:** diverse, a huge part of the brand (owner, 2026-12-09): any heritage, majority-group people included, and varied across pieces. Name each person's complexion or heritage in the prompt so the model does not pick a default. No unintended racial juxtapositions.
- **Tone:** positive and affirming. No hearts, no calls to action, no posting-cadence promises, no health claims, no money or luxury imagery.
- **Never full black. Transitions run 0.5 to 0.8 s and fit the moment. The end fades for a clean loop.**
