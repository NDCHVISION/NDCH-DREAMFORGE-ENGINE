# Source

- Upstream: https://github.com/Leonxlnx/cinetic (Cinetic v3)
- Commit: `3f7836b6b7b49f09c4b9768d8930b1ca8004164b` (pinned 2026-12-19)
- Licence: MIT (see `LICENSE` in this folder). Nothing from upstream is committed here except its `LICENSE`.
- `scripts/fetch_upstream.mjs` clones that exact commit into `upstream/`, which is git-ignored. Only `skills/cinetic-studio/scripts`, `references` and `assets` are used.
- Why it is here: the owner shared justinmendez.ai's Instagram reel (DhGQz4coM9v, 2026-12-19) on an AI motion-graphics skill trending #2 on GitHub, "with deterministic tools that your agent needs to make fine-grain edits" and get pacing and timing right. The owner asked for it in the hub, used innovatively.

## Review at pin time (2026-12-19)

A pattern scan of `skills/cinetic-studio/scripts` (network calls, environment and credential reads, shell strings, eval) found nothing of concern. The tools run ffmpeg and ffprobe as argument lists with `-protocol_whitelist file,pipe`, so they read local files only. `sound.py` parses URLs from its own catalogue but does not download; the hub does not use it. This was a scan, not a line-by-line audit. Re-scan before moving the pin.

## Proven in the hub

2026-12-19: `ndch_check.py` on the released 035 BACKWASH and 034 ANECHOIC files, and `take_shootout.py` on ANECHOIC's four free-lane music beds against its picture. See `docs/cinetic/TRIAL_2026-12-19.md`.
