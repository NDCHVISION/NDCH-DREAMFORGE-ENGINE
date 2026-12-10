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
