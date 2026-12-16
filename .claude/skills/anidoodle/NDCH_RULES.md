# anidoodle in DreamForge: NDCH rules

Read this before the upstream instructions. Where they differ, this file wins.

## What it installs or runs (each needs the user's yes the first time on a machine)

- `scripts/fetch_upstream.mjs`: a `git clone` of the pinned commit in `SOURCE.md` (95 MB clone; the skill itself is 17 MB).
- Node 18+, ffmpeg, Chrome/Chromium. `npm ci` inside the fetched engine. Narration through Gemini, OpenAI or ElevenLabs is optional and paid; NDCH songs do not need it.

## Where it fits

- **Use it freely** for FREQ and REALMS videos, title cards, Shorts hooks and moving covers.
- **DreamForge reels** keep their own pipeline (`express-build`) and cinematic look. Use this skill there only for an insert the user asks for.
- **Best for:** Title cards and hooks that draw themselves; a painted or inked world for a whole REALMS song; a still in the house style for a cover.

## NDCH rules

- **Audio is the binaural master.** A music video uses the track's `_binaural` mix and nothing else. The final encode is AAC, so run the track's QC (`npm run freq:qc` or `npm run realms:qc`) on the exact upload file.
- **Narration stays off.** Do not send text to Gemini, OpenAI or ElevenLabs. NDCH songs carry their own vocal.
- **Its own score stays off for songs.** The engine can compose music; for a FREQ or REALMS video the only audio is the track's binaural master.
- **Release numbers and labels** follow `realms/README.md`: the slot number, the binaural line, and the file-name stem.
- **Captions meet the caption law:** cream body `#F5F2EB` at 4.5:1 or better, hook gold at 3:1, a soft dark shadow on every word, never over a face or the key action. Captions match the sung words exactly.
- **Brand:** NDCH black, gold and cream lead. The flat mark from `assets/brand/flat/` goes in the corner, gold on dark and cream on bright. The full gold emblem is for title cards only.
- **Casting:** diverse, a huge part of the brand (owner, 2026-12-09): any heritage, majority-group people included, and varied across pieces. Name each person's complexion or heritage in the prompt so the model does not pick a default. No unintended racial juxtapositions.
- **Tone:** positive and affirming. No hearts anywhere, no calls to action, no posting-cadence promises, no health claims, and no money or luxury imagery.
- **Never full black. Transitions run 0.5 to 0.8 s and fit the moment. The end fades for a clean loop.**
- **Formats:** deliver 16:9 and 9:16. Keep the key action inside the centre 9:16 band, or export each format natively.
- **Show the user the storyboard and the look frames before building,** as upstream also requires.
- **Where projects live:** `renders/anidoodle/<track-id>/` (git-ignored). When done, copy NDCH's own work (storyboard, scene source, style choices) into the track's `mv/` folder so it is kept.
