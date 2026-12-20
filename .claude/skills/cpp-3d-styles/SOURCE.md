# Source

- Upstream: https://github.com/petergpt/cpp-3d-styles (Peter Gostev)
- Commit: `839fc738a85513fc7bd14fb36076029e3d6ac89f` (pinned 2026-12-15)
- Licence: MIT (see `LICENSE` in this folder). It covers the code, skill, recipes and upstream's original films; Apple footage used in one upstream demo is excluded and is never fetched here.
- Fetched: the `skills/code-to-video-cpp` folder only (sparse, shallow, about 86 MB). Nothing from upstream is committed here except its `LICENSE`.
- Why it is here: the owner shared asharasjad's Instagram reel on the repo (Dg83sEcsJ69, posted 2026-12-14) on 2026-12-15 and asked for a trimmed, NDCH-adapted trial.

## Review at pin time (2026-12-15)

A pattern scan of the fetched folder (network calls, shell pipes, credential or key reads, instructions aimed at the agent) found nothing of concern: the scripts are local Python and C++ with no network access. Upstream's skill names a GPT model for review; the hub replaces that with `gemini-review` (see `NDCH_RULES.md`). This was a scan, not a line-by-line audit. Re-scan before moving the pin.
