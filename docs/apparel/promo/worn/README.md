# Worn-shirt videos (Dec 21, 2026)

Product-tagged TikTok posts need a person and constant movement. The Dec 18, 19 and 20 animated posts were flagged
as still-frame content; the shirt-photo hold (about 7.5 to 10 s) barely moved.

Method, all on the free lane:
1. FLUX start frames of a person in a BLANK black tee, head cropped out.
2. `src/comp.py` lays the real print file on the shirt at the product photo's scale.
3. Wan 2.2 animates it (`src/motion_prompts.json`).
4. `src/track.py` tracks the print; `src/build.py` removes the model's garbled lettering, puts the real print back and cuts the edit.

Scripts keep the cloud workspace paths. Rules: no held product photo, AI-generated label on, shirt must match the listing.

- [x] Leaving Early worn v3 rendered (v1 and v2 replaced)
- [x] Gemini review, three rounds, not passed (see `reviews/SONNARA91_LEAVING_EARLY_WORN/rounds.md`)
- [ ] Owner decides on the opening fix
- [ ] TikTok pre-check, then post as the single test
