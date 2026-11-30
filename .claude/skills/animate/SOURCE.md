# Source

- Upstream: https://github.com/cth9191/animate
- Commit: `7e5eb56feb2dd573f890e1b7b34748af43d58263` (pinned 2026-11-29)
- Licence: MIT (see `LICENSE` in this folder).
- Size: 19 MB clone; the skill itself is 4 MB. Nothing from upstream is committed here except its `LICENSE`.
- `scripts/fetch_upstream.mjs` clones that exact commit into `upstream/`, which is git-ignored.

## Review at pin time (2026-11-29)

A pattern scan of the pinned commit (shell pipes to `sh`, credential reads, telemetry, remote `fetch`, instructions aimed at the agent) found nothing of concern. Scripts shell out to ffmpeg and a headless browser, as expected. This was a scan, not a line-by-line audit. Re-scan before moving the pin.
