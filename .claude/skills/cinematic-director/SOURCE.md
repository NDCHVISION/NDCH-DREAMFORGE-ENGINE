# Source

- Upstream: https://github.com/wuwangzhang1216/DirectorSKILL
- Commit: `c65ae0d14457053efb1e354c7e7f7e120d97fad1` (last upstream commit 2026-08-31; pinned 2026-11-30)
- Licence: MIT. See `LICENSE` in this folder.
- Size: 2 MB. Nothing from upstream is committed here except its `LICENSE`.
- `scripts/fetch_upstream.mjs` clones that exact commit into `upstream/`, which is git-ignored.

## Review at pin time (2026-11-30)

A pattern scan of the pinned commit (shell pipes to `sh`, credential reads, telemetry, global installs, instructions aimed at the agent) found nothing of concern. This was a scan plus a read of `SKILL.md`, not a line-by-line audit. Re-scan before moving the pin.
