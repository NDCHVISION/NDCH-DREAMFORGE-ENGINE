# REALMS 001 · Abundance · look test

Same concept drawn in two engines so the owner can pick one before any video, storyboard or build.

**Concept.** One greenhouse workshop, seen from the same bench all song long. The intro opens at dawn in the rain: blue-grey glass, a lamp, an open ledger, seed envelopes (okra, basil, marigold), seedlings and a brass bell, with the first warm light breaking in at the top right. In the verses the light climbs and the plants grow; in the chorus the glass turns gold, the roof vents open, the bell rings and the singer moves through the room with a watering can. By the bridge and final chorus everything is in bloom and the glass door swings outward onto a morning field. The image to remember: the singer standing in that open door, arms wide, with the full greenhouse behind. No money or luxury imagery; the "books" are a seed ledger and the abundance is what grows.

| Moment | Caption (sung words) | Time (approx.) |
|---|---|---|
| Intro | Light on the glass... | ≈0:05 |
| Chorus 1 | This is abundance, an open room, | ≈1:16 |
| Final chorus | I keep the books and I ring the bell. | ≈3:58 |

Times are estimates from the loudness map and DUET_ORDERS timings; they are not aligned to the words yet.

- `animate/`: piece source for the animate engine (cut paper). Build and still with the skill's `tools/build.mjs` and `tools/still.mjs` (see `.claude/skills/ANIMATION_SKILLS.md`).
- `anidoodle/abundance.ts`: the folk-tale gouache film for anidoodle's `canvas-core`. Stills only: it runs at 60 bpm for the 30 fps grid; a real video needs 23 or 46 fps for the song's 92 BPM.
- `overlay.py`: draws the NDCH caption (Cormorant Garamond Bold 88 px, cream #F5F2EB, soft dark pool and shadow, bottom 15%) and the flat cream mark, the same for both engines, and prints the measured caption contrast.
- `contact_sheet.py`: builds the side-by-side sheet.

Stills are not committed; they are in the project files (`realms/001_abundance_look/`).
