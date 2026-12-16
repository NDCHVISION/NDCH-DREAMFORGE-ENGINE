# Source: Instagram Agent Skill, slop lexicon (trial)

- Upstream: https://github.com/Jakeschincariol/instagram-agent-skill
- Commit: `d03c56bb598be770c60b201f94237e5d1a4268a6` (pinned 2026-12-16)
- Licence: MIT (see `LICENSE` in this folder).
- Found through an Instagram reel (@_post2all, "5 Claude skills") the owner shared on 2026-12-15.

## What was taken

| Upstream | Where it went | Change |
| --- | --- | --- |
| `skills/ig-human/slop.json` (words, phrases, structures) | `config/copy-lint/slop.json` | `realm` dropped (REALMS is a series name); `caps-shout` and `hashtag-wall` dropped (NDCH titles are caps and NDCH uses hashtags on every post); `emoji-bullets` needs two lines so the required headphones line passes; regexes converted to JavaScript. These are **warnings** only. |
| `skills/ig-human/humanize.py` (invisible and typographic passes) | `lib/copy-lint.ts` `strayInvisibles`, `fixCopy` | rewritten in TypeScript; only the mechanical fixes (dashes, invisible characters). Wording is never rewritten by code. |

The hard rules (em dash, spaced en dash, invisible characters, "noise", "the work") are the owner's own NDCH rules, written in the hub.

## What was left out, and why

- **The 13 writing skills** (`ig-reel`, `ig-caption`, `ig-carousel`, `ig-dm`...): `hook-lab`, the post kit and the caption formats already cover them in NDCH's voice.
- **`hookscore.py`, `beats.py`**: `hook-lab`'s 8 checks are the hub's hook standard; a second scorer would compete with it.
- **`detect.py`**: scores contractions and personal pronouns per 100 words, which punishes NDCH's short, plain lines; it tunes for AI detectors, not for the brand.
- **`caption.py`**: its useful checks (hashtag cap of 5 on Instagram, first line) are already in `validatePost`.
- **`swipe.py`, the plugin and marketplace files**: not needed.
- The reel's paid tool (post2all) and its comment-for-link funnel: not used.

## Review at pin time (2026-12-16)

`humanize.py`, `detect.py`, `caption.py` and `slop.json` were read in full: standard-library Python, local file input and output, no network calls, no installs. Nothing upstream is executed by the hub; only the lexicon data is used.
