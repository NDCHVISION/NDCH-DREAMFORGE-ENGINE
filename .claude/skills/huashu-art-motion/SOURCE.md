# Source

- Upstream: https://github.com/alchaincyf/huashu-art-motion
- Commit: `9febcecee7e146cc2785beead188a5ae0e21eb65` (pinned 2026-11-29)
- Licence: MIT (see `LICENSE` in this folder).
- Size: 144 MB clone (demo media and scripts). Nothing from upstream is committed here except its `LICENSE`.
- `scripts/fetch_upstream.mjs` clones that exact commit into `upstream/`, which is git-ignored.

## Review at pin time (2026-11-29)

A pattern scan of the pinned commit (shell pipes to `sh`, credential reads, telemetry, remote `fetch`, instructions aimed at the agent) found nothing of concern. Scripts shell out to ffmpeg and a headless browser, as expected. This was a scan, not a line-by-line audit. Re-scan before moving the pin.
