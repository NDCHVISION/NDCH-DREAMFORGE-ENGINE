# Source: Ootto content skills (trial)

- Upstream: https://github.com/Ootto-AI/claude-content-skills
- Commit: `691875ac3eafaf84ec0bdb0283728c85d2cb3413` (pinned 2026-12-09)
- Licence: MIT (see `LICENSE` in this folder).
- Found through an Instagram reel (@brainbiteshqq, "Content Skills") the owner shared on 2026-12-08.

## What was taken

| Upstream skill | Where it went | Change |
| --- | --- | --- |
| `virality` | SKILL.md sections 1, 2, 4 | 8-point first-3-seconds checklist and flop read, rewritten for NDCH (line on screen from frame one, no logos, no selling, abstract-only openings flagged) |
| `viral-hook-writer`, `ab-hook-tester` | SKILL.md sections 2, 3 | three openings by mechanism; one-variable A/B design tied to GROWTH_PLAYBOOK Trial Reels |
| `reel-analyzer` | SKILL.md section 5 | teardown prompt for rule 35 research; no downloading |
| `comment-mining` | SKILL.md section 6 | feeds the Critiques table in REEL_STATS.md |
| `hook-mining` + `mine_hooks.py` | SKILL.md section 7, `mine_hooks.py` | script copied unchanged apart from a header; run with `python3 -I` |
| (new) | `hook_frames.sh` | ffmpeg contact sheet of 0 / 0.5 / 1 / 2 / 3 s plus a static check (SSIM 0.5 s vs 3 s) |

## What was left out, and why

- **`agent-reach`**: scrapes Reddit and downloads reels. Against GROWTH_PLAYBOOK's "avoid scrapers" and a ban risk for the brand.
- **`comment-responder`, `dm-script-writer`, auto-posting via Ootto**: comment replies already run on the owner's automation; Ootto is a paid service.
- **`content-factory`, `content-calendar`, `best-time-scheduler`, `caption-and-hashtags`**: the post kit, scheduling rules and caption formats already cover these.
- **`humanizer`**: the hub's voice rules and the stop-slop skill cover it.
- **The plugin / `install.sh`**: would add about 55 generic marketing skills to every session.

## Review at pin time (2026-12-09)

The six source SKILL.md files and `mine_hooks.py` were read in full: prompts and a local CSV parser, no network calls, no installs. `hook_frames.sh` was tested on a hub clip (moving, exit 0) and on a 4 s grey clip (static, exit 2); `mine_hooks.py --selftest` passes.

## Added 2026-12-09: outlier scan (section 8, `outlier_scan.py`)

- Source: an Instagram reel the owner shared on 2026-12-09 (@nostro_ai, https://www.instagram.com/reel/Dfaq-ufOEf-/), promoting Gump's "Viral Map" and "Super Search". Its claim: line up about 6,000 viral videos by views and you get a bell, most in the middle and very few past 100 million; study only the ones that already beat the curve, broken down by hook, format, the second people leave, and the template underneath.
- **Taken:** the method only (outlier selection, then hook / format / drop-off / template). Written fresh for the hub; no upstream code exists to copy.
- **Left out:** Gump itself. It is a third-party service whose link is given only to people who comment "NICHE" on the reel, and it would mean a paid account and a scraped data set. The free route here uses numbers read on the platforms or from the official YouTube Data API.
- `outlier_scan.py --selftest` passes; tested on a sample CSV. Standard library only, no network calls.


## Added 2026-12-15: mirror check (section 9)

- Source: an Instagram reel the owner shared on 2026-12-15 (@hilzuckerman, https://www.instagram.com/reel/DgYhIqDt5xR/): "Stop writing hooks. Start writing mirrors", three ways to turn a topic line into one that names the viewer's moment.
- **Taken:** the three methods and the 3-second "that's me" test, rewritten with NDCH examples. The owner asked for it as an option, not a required gate.
- **Left out:** the "comment MIRROR and I'll send you my guide" DM funnel (NDCH_RULES.md: not selling reels; a keyword funnel was judged premature for NDCH in Dec 2026).

## Added 2026-12-30: TikTok photo formats (section 13)

- Source: an X post the owner shared on 2026-12-30 (@hookmatters, https://x.com/hookmatters/status/2138083922940661816), six TikTok slideshow formats with one example each. It says they come from 10,000+ slideshows in December 2026.
- **His numbers, not checked by us:** the flip example 3.9M views and 128K shares on 1.4K followers; the notes list 1.6M views and 166K saves on 578 followers (about 10% saved).
- **Read with care.** Only winners are shown, so there is no hit rate. He sells marketing services. The post says each format passed 10M views, but the notes-list examples shown add up to about 8.3M.
- **Taken:** the shape of two formats, rewritten for NDCH. No wording, photo or app screen reused.
- **Left out:** the text story, the receipt, the before and after, and the send-this quiz (reasons in section 13). His data was scraped; we did not scrape anything, and the hub's no-scrapers rule stands.
