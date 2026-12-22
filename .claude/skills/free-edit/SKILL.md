---
name: free-edit
description: >-
  Turn raw clips into a finished 1080x1920 NDCH cut for free, by editing a list instead of a timeline: takes out dead air, fillers and repeated lines from on-camera footage, or lays silent clips (free-lane Wan shots, Runway stems, phone footage) under a voiceover or song, with house captions, ducked music and mastering, then checks the result against the release gate and against a style profile learned from NDCH's own best reels. Use when the owner sends raw video to edit, for talking-head parts, to assemble free-lane clips into a whole video, to recut a reel from its stems, or when asked how a cut compares with our best ones.
---

# Free edit

Full method, limits and trial results: `docs/FREE_EDIT.md`. Code: `lib/free-edit.ts`, `scripts/free-edit.ts`.

**You run this, not the owner.** Ask only before anything paid or before posting.

0. Recutting a reel that already exists? Use its approved clips in `reels/express/presets/<ID>/`, not the raw stems: the stems still hold faults the owner had fixed.
1. `npm run edit -- plan <clips or folder> --id <name>` with `--voice`, `--music` or both for silent clips. Clips are used in file-name order, so name them in story order.
2. **Read `edit.json` and look at `sheet.jpg`. The draft is a start, not the edit.** Check in this order:
   - talking: every entry in `dropped`. If a repeat was deliberate, move it back into `segments`.
   - does each picture match the line spoken over it? Move `in`, `out` and clip changes until it does.
   - every punched-in shot: set `focus` on the face, hands or object. The default crop is the middle.
   - fix misheard names in `captions.words`; put one or two words in `highlight_words`; bright film: `"backing": "contact_shadow"`.
   - blends go in `clip_transitions`, each with a `note` (TRANSITIONS.md, `edit-flow`). Montage only.
3. `npm run edit -- render renders/edits/<name>/edit.json --draft` until every gate check passes. Fix the edit list, never the gate.
4. Render once without `--draft`, watch the sheet of the finished file, then `gemini-review` (rule 36) before release.

The style check is advice. A hub rule beats the profile, and a good reason beats both: say it in the PR.
