# huashu-art-motion in DreamForge: NDCH rules

Read this before the upstream instructions. Where they differ, this file wins.

## What it installs or runs (each needs the user's yes the first time on a machine)

- `scripts/fetch_upstream.mjs`: a `git clone` of the pinned commit in `SOURCE.md` (144 MB clone (demo media and scripts)).
- Node 18+, ffmpeg, Chrome/Chromium; some scripts use Python. Read the upstream requirements before installing anything.

## Where it fits

- **Use it freely** for FREQ and REALMS videos, title cards, Shorts hooks and moving covers.
- **DreamForge reels** keep their own pipeline (`express-build`) and cinematic look. Use this skill there only for an insert the user asks for.
- **Best for:** The ink-wash mountain look; slow, contemplative realms (Sanctuary, Foresight, Legacy); animating a ChatGPT cover image.

## NDCH rules

- **Audio is the binaural master.** A music video uses the track's `_binaural` mix and nothing else. The final encode is AAC, so run the track's QC (`npm run freq:qc` or `npm run realms:qc`) on the exact upload file.
- **Voice features stay off:** no narration API calls, no voice cloning, no system-voice capture. Do not ask for or use their API keys.
- **"Reverse a reference animation"** is for studying technique only. Never rebuild someone else's published work as an NDCH video.
- Upstream is in Chinese. Write NDCH's own notes and storyboard in English.
- **Release numbers and labels** follow `realms/README.md`: the slot number, the binaural line, and the file-name stem.
- **Captions meet the caption law:** cream body `#F5F2EB` at 4.5:1 or better, hook gold at 3:1, a soft dark shadow on every word, never over a face or the key action. Captions match the sung words exactly.
- **Brand:** NDCH black, gold and cream lead. The flat mark from `assets/brand/flat/` goes in the corner, gold on dark and cream on bright. The full gold emblem is for title cards only.
- **Casting:** diverse, a huge part of the brand (owner, 2026-12-09): any heritage, majority-group people included, and varied across pieces. Name each person's complexion or heritage in the prompt so the model does not pick a default. No unintended racial juxtapositions.
- **Tone:** positive and affirming. No hearts anywhere, no calls to action, no posting-cadence promises, no health claims, and no money or luxury imagery.
- **Never full black. Transitions run 0.5 to 0.8 s and fit the moment. The end fades for a clean loop.**
- **Formats:** deliver 16:9 and 9:16. Keep the key action inside the centre 9:16 band, or export each format natively.
- **Show the user the storyboard and the look frames before building,** as upstream also requires.
- **Where projects live:** `renders/huashu-art-motion/<track-id>/` (git-ignored). When done, copy NDCH's own work (storyboard, scene source, style choices) into the track's `mv/` folder so it is kept.
