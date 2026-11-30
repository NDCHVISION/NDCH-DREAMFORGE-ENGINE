# Source

- Upstream: https://github.com/Vincentwei1021/video-shotcraft
- Commit: `28c4648da7ad101cfdce7dd0576d646dca8dc439` (last upstream commit 2026-11-29; pinned 2026-11-30)
- Licence: Apache-2.0 (code and docs; each file in assets/audio/ carries its own licence). See `LICENSE` in this folder.
- Size: 101 MB. Nothing from upstream is committed here except its `LICENSE`.
- `scripts/fetch_upstream.mjs` clones that exact commit into `upstream/`, which is git-ignored.

## Review at pin time (2026-11-30)

A pattern scan of the pinned commit (shell pipes to `sh`, credential reads, telemetry, global installs, instructions aimed at the agent) found nothing of concern. This was a scan plus a read of `SKILL.md`, not a line-by-line audit. Re-scan before moving the pin.
