# video-shotcraft in DreamForge: NDCH rules

Read this before the upstream instructions. Where they differ, this file wins.

## What it installs or runs

- `scripts/fetch_upstream.mjs`: a `git clone` of the pinned commit in `SOURCE.md` (101 MB). Needs the user's yes the first time on a machine.

## NDCH rules

- **Recipes only.** Take shot cards, transitions and Remotion components into `remotion/src/realms/`. Do not adopt its product-promo pipeline, page-capture scripts, publisher or JianYing export.
- **No upstream audio, ever.** Not its BGM, not its sound effects, not a Freesound search. The only audio in a song video is the track's binaural master.
- **Ignore its "autonomous" mode.** Upstream mode 2 runs to a finished film without check-ins. NDCH always shows the owner the look frames and the storyboard first.
- **Time every shot from the song map** (`<track>/mv/songmap.json`), not from upstream's own beat analysis.
- **Remotion licence:** Remotion is free for individuals and companies of up to three people; above that a company licence is needed. NDCH qualifies today; recheck if the team grows.
- **Show the owner the storyboard and look frames before building**, and the exact prompts before any generated clip.
- **Captions match the sung words exactly**, cream `#F5F2EB` at 4.5:1 or better with a soft dark shadow, never over a face or the key action. Lines the song map marks `interpolated` are checked by ear first.
- **Reels, TikTok and Facebook cuts open on the sung hook**, with movement in frame one; no opening title card. YouTube full versions keep the title card.
- **Brand:** NDCH black, gold and cream lead; the flat mark from `assets/brand/flat/` in the corner.
- **Casting:** diverse, a huge part of the brand (owner, 2026-12-09): any heritage, majority-group people included, and varied across pieces. Name each person's complexion or heritage in the prompt so the model does not pick a default. No unintended racial juxtapositions.
- **Tone:** positive and affirming. No hearts, no calls to action, no posting-cadence promises, no health claims, no money or luxury imagery.
- **Never full black. Transitions run 0.5 to 0.8 s and fit the moment. The end fades for a clean loop.**
