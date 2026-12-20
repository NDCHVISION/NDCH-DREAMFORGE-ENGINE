# animate in DreamForge: NDCH rules

Read this before the upstream instructions. Where they differ, this file wins.

## What it installs or runs (each needs the user's yes the first time on a machine)

- `scripts/fetch_upstream.mjs`: a `git clone` of the pinned commit in `SOURCE.md` (19 MB clone; the skill itself is 4 MB).
- Node 18+, Playwright with Chromium, ffmpeg. Upstream suggests `npm i -g playwright`; install it locally in the project instead.

## Where it fits

- **Use it freely** for FREQ and REALMS videos, title cards, Shorts hooks and moving covers.
- **DreamForge reels** keep their own pipeline (`express-build`) and cinematic look. Use this skill there only for an insert the user asks for.
- **Best for:** A storybook world per song with real scene changes (the "Life Under the Soil" look); 45–60 s Shorts; matching a look from the owner's reference images.

## NDCH rules

- **Audio is the binaural master.** A music video uses the track's `_binaural` mix and nothing else. The final encode is AAC, so run the track's QC (`npm run freq:qc` or `npm run realms:qc`) on the exact upload file.
- **Its synthesized score stays off for songs.** Use upstream's "music track" option with the track's binaural master.
- **Fact checks:** upstream web-checks on-screen claims. NDCH videos show lyrics, not claims, so this rarely applies.
- Skip `npm i -g`; install Playwright in the project folder.
- **Release numbers and labels** follow `realms/README.md`: the slot number, the binaural line, and the file-name stem.
- **Captions meet the caption law:** cream body `#F5F2EB` at 4.5:1 or better, hook gold at 3:1, a soft dark shadow on every word, never over a face or the key action. Captions match the sung words exactly.
- **Brand:** NDCH black, gold and cream lead. The flat mark from `assets/brand/flat/` goes in the corner, gold on dark and cream on bright. The full gold emblem is for title cards only.
- **Casting:** diverse, a huge part of the brand (owner, 2026-12-09): any heritage, majority-group people included, and varied across pieces. Name each person's complexion or heritage in the prompt so the model does not pick a default. No unintended racial juxtapositions.
- **Tone:** positive and affirming. No hearts anywhere, no calls to action, no posting-cadence promises, no health claims, and no money or luxury imagery.
- **Never full black. Transitions run 0.5 to 0.8 s and fit the moment. The end fades for a clean loop.**
- **Formats:** deliver 16:9 and 9:16. Keep the key action inside the centre 9:16 band, or export each format natively.
- **Show the user the storyboard and the look frames before building,** as upstream also requires.
- **Where projects live:** `renders/animate/<track-id>/` (git-ignored). When done, copy NDCH's own work (storyboard, scene source, style choices) into the track's `mv/` folder so it is kept.
