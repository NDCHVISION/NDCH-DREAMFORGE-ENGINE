# Source

- Upstream: https://github.com/NVlabs/nanolize, folder `nano-skill/nano-code2video`
- Commit read: `b184db3` (2026-12-21)
- Licence: Apache-2.0, Copyright (c) 2026 NVIDIA CORPORATION & AFFILIATES (see `LICENSE`)
- Why it is here: the owner shared a post about it on 2026-12-23 and said yes to a trimmed 1080p trial.

## Changed from upstream

Rewritten in the hub's words and cut to about a third. Nothing upstream is fetched, installed or run.

- 1080x1920 replaces its 1280x720 and 1920x1080 templates.
- Dropped: its capture driver, per-stack references, audio synthesis, title and end cards (the hub has its own), and its advice to shorten names and squeeze statements to save tokens.
- Added: stills from the same code path as the render, a full-size frame check, the hub's gates.
- It bans saved progress and resume. The hub does not: long renders here keep theirs.

## Its claims

NVIDIA's page compares a model with and without the skill, one run each, on code size, tokens and cost. It does not score quality. "Better than GPT Astra" is the post's wording, and nothing found backs it.
