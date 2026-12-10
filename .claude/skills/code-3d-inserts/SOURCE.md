# Source

- Upstream: https://github.com/artemnovitckii/claude-animation-skills
- Commit: `53f914f7c694b4d4db707e34ebf9af5b3fc18814` (pinned 2026-12-10)
- Licence: MIT (see `LICENSE` in this folder). Bundled fonts are OFL.
- Size: about 3 MB clone. Nothing from upstream is committed here except its `LICENSE`.
- `scripts/fetch_upstream.mjs` clones that exact commit into `upstream/`, which is git-ignored.
- Why it is here: the owner shared sina.growthtech's reel "how to program your AI agent to make high quality 3D animated videos" (Instagram DgwOU9mz33S, 2026-12-09). The reel's demo clips are code-built 3D: exploded hardware views with labels and kinetic captions. This pack is the free, open-source, code-only build of that format, and it renders with HyperFrames, which the hub already uses. The reel's own skill is gated behind a comment-for-DM and was not used.

## Review at pin time (2026-12-10)

A pattern scan of the pinned commit (shell pipes to `sh`, credential reads, telemetry, remote fetches, instructions aimed at the agent) found nothing of concern. Downloads are limited to npm packages, Playwright's Chromium, GSAP from cdnjs and, only with `--voice`, the Kokoro voice and Parakeet word-timing models from GitHub releases. `stick-figure` has an optional ElevenLabs voice script that reads a key; it is outside the adopted set. This was a scan, not a line-by-line audit. Re-scan before moving the pin.

## Not yet proven in the hub

No render has been made from this pin inside the hub yet. The first use is a test render (see `SKILL.md`), checked against the hub's render standard before anything ships.
