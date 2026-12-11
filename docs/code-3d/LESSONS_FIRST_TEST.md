# code-3d-inserts: first test (2026-12-10)

Two silent test clips rendered from the pinned upstream with the owner's yes. Specs are in this folder.

| Clip | Spec | Render time | Output |
| --- | --- | --- | --- |
| exploded-view, "The Phone / What it costs you" | `ndch_phone_exploded_view_test.breakdown.json` | ~2 min (WebGL, headless) | 1080x1920, 30 fps, 4.8 s, H.264 ~4.6 Mbps |
| line-tree, "one rep. / then the next." | `ndch_one_rep_line_tree_test.dankoe.json` | ~15 s | 1080x1920, 30 fps, 4.6 s, H.264 ~3.6 Mbps |

## What worked
- Setup (`kit/setup.sh`, no `--voice`) ran clean in the cloud workspace; both builders ran first time.
- Gold accent `#C9A24A` on numbers and leader dots reads well on the dark studio backdrop.
- Hard, plain labels ("drains before you do", "tuned to keep you") land; the format carries the NDCH voice.
- The line tree is clean and fits compounding lines.

## Fix before a reel uses them
1. **Label notes over ~20 characters wrap** ("the side you never see" broke to two lines). Keep notes to 20 or fewer.
2. **The phone's lock screen is a purple gradient**, off-palette. Copy `template.html` per reel and repaint the screen texture black/gold, or show the NDCH mark on it.
3. **The line tree is white only** (no accent field). For NDCH, copy its `template.html` and make the tips and dot gold, the strokes cream.
4. **Bitrate is ~4 Mbps from HyperFrames.** Fine for an insert, since the reel's final encode sets the standard (10 Mbps+ or CRF 18 or lower). A standalone Short from these must be re-encoded to standard, with the brand mark and audio added.
5. Both clips need audio, the NDCH mark (standalone use) and a fitted transition from the reel pipeline. They are not posts on their own.

## Gold pass (same night)
Fixes 1-3 done: NDCH templates in `.claude/skills/code-3d-inserts/templates/` (line tree: gold dots, cream hairlines, near-black ground; exploded view: black-to-gold lock screen, cream labels), applied by `scripts/make_insert.py`. Gold specs: `*_gold.*.json` in this folder. Lesson: a code comment pasted mid-line in a template silently kills the draw call after it (the first gold render had a blank, over-lit screen). Snap and look after every template edit.
