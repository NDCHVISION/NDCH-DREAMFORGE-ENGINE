# Source

- Upstream: https://github.com/alexgreensh/anidoodle
- Commit: `4ae27d2c281fcfd01bce87ab13dc5ad4df81a795` (pinned 2026-11-29)
- Licence: Apache-2.0 (see `LICENSE` in this folder).
- Size: 95 MB clone; the skill itself is 17 MB. Nothing from upstream is committed here except its `LICENSE`.
- `scripts/fetch_upstream.mjs` clones that exact commit into `upstream/`, which is git-ignored.

## Review at pin time (2026-11-29)

A pattern scan of the pinned commit (shell pipes to `sh`, credential reads, telemetry, remote `fetch`, instructions aimed at the agent) found nothing of concern. Scripts shell out to ffmpeg and a headless browser, as expected. This was a scan, not a line-by-line audit. Re-scan before moving the pin.
