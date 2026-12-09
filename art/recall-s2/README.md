# THE RECALL · Season 2 (THE POT): production

Story, character locks and the ten lines: [STORY.md](STORY.md). Post kit: `posts/artifacts/009_THE_RECALL_S2.json`.

## Where it was made

ChatGPT project **NDCH _IMAGE_AESTHETIC** (the RECALL home, same as Season 1 and the covers):
- Character lock chat: https://chatgpt.com/g/g-p-6a868e9e43888191b583af840fcebb58-ndch-image-aesthetic/c/6b18a087-4270-83e8-bb8e-544c6c805a19 (lock V3 9.7, slides I-III)
- Slides IV-X chat: https://chatgpt.com/g/g-p-6a868e9e43888191b583af840fcebb58-ndch-image-aesthetic/c/6b18a6a9-f350-83e9-890a-2286322019ed (started with the lock sheet and slide III attached)

## Pipeline (what changed from Season 1)

1. **Character lock first** (`lock/RECALL_S2_character_lock_MASTER.png`): Anansi with a true spider head and eight eyes, Ntikuma, the pot. Season 1's slides 06-10 and cover had a lidded pot for a head; Season 2 locks anatomy before any slide.
2. **Textless 2:3 art** (`art/NN_*.png`, 1024x1536). ChatGPT draws no text. One master per slide feeds the 4:5 carousel, the 9:16 TikTok version and the reel, with no outpainting of figures.
3. **Type and emblem in code**: `python3 layout.py <art> <n> <out_prefix>` sets the header, the line (`lines.json`) and the official emblem (`assets/brand/ndch_emblem_gold_rgba.png`) in Cormorant Garamond: identical on every slide, no typos. Per-slide framing for the carousel in `FIT` (slide VI is scaled to 0.92 with its edges extended so the father stays in frame). TikTok versions put the art at the top and the lines below every subject, clear of TikTok's buttons and caption.
4. **Grades** in `art/grades.json` (ChatGPT strict scores, every round). Legs and eyes counted by hand at full size on every slide.

## Lessons (carry into Season 3 and every ChatGPT carousel)

- ChatGPT's file library is full: it cannot reuse its own earlier render ("keep the composition", "regenerate this" fail with "please reattach"). Every prompt describes the full scene from scratch; post-fixes are uploaded as new attachments.
- Eight legs: side-on and three-quarter climbing poses lose a leg behind the body or the pot. Dorsal views (seen from the back, four legs fanned each side) count cleanly every time. Say "FOUR on the left and FOUR on the right".
- Eyes: the model drifts to 10-14 eyes. Spell out the eight-eye arrangement in every prompt; remove surplus small eyes in code (OpenCV inpaint, a few pixels each) and re-grade the corrected file.
- Gestures: one clear gesture per character. "One leg pointing up and one on his back" read as extra limbs (VII v1).
- The son must read as lean and serious, never round or toy-like (VI v2 was "bulbous", 8.7).
- "Seen from behind" means no eyes visible (X v1 showed faces, 8.8).
- ChatGPT's own LOCK is not final: IV v1 was scored 9.5 with a beetle-like split abdomen and six legs. Look at every image at full size before accepting it.

## Grades

| # | Slide | Score | Notes |
|---|---|---|---|
| I | THE GATHERING | 9.5 | |
| II | THE SEAL | 9.65 | v2: camera pulled back, eight eyes |
| III | THE TREE | 9.5 | |
| IV | THE CLIMB | 9.4 | dorsal camera; 12 eyes cut to 8 in code |
| V | THE FALL | 9.4 | 10 eyes cut to 8 in code |
| VI | THE WITNESS | 9.3 | v3: lean Ntikuma from behind |
| VII | THE WORDS | 9.3 | ninth leg and ninth eye removed in code |
| VIII | THE SUMMIT | 9.4 | ninth eye removed in code |
| IX | THE BREAK | 9.5 | the climax |
| X | THE QUESTION | 9.3 | v2: both seen from behind |

Average 9.43. Six slides sit below Season 1's 9.5 bar (IV, V, VI, VII, VIII and X at 9.3-9.4); in each case ChatGPT judged a further round more likely to break anatomy than improve the slide.
