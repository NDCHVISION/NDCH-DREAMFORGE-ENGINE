# Source

- Upstream: https://github.com/Graphify-Labs/graphify (PyPI package `graphifyy`, two y's, while the `graphify` name is reclaimed)
- Version: `graphifyy==0.9.129` (pinned 2026-12-10). Install only this exact pin from PyPI; look-alike package names are a typosquat risk.
- Licence: Apache-2.0 (with an MIT file and NOTICE in the wheel). Nothing from upstream is committed here.
- Why it is here: the owner shared darveloff's reel "Claude killed the token problem" (Instagram DgUg_JoBoeB, 2026-12-09). The reel's repo is gated behind a comment-for-DM and was not used; this is the public tool it describes.

## What the trial uses, and what it does not

- **Used:** `graphify update .`, the code-only AST pass (tree-sitter). No LLM, no network, no Claude tokens, code never leaves the machine. About 11 s on the hub (852 code files, 5,842 nodes, 9,730 edges).
- **Used:** `graphify hook-guard`, through `.claude/hooks/graphify-guard.mjs`, which adds a short advisory note before Grep/Read/Glob/Bash. Never blocking (no `--strict`).
- **Not used:** `/graphify` semantic extraction of docs, images and video. It sends non-code files to an LLM and spends tokens. The hub holds hundreds of stills, covers and renders, so this stays off without the owner's yes.
- **Not used:** `graphify install` / `graphify claude install`. They write to `~/.claude` and to `CLAUDE.md`; the committed wrapper replaces them.
- **Not used:** community labelling (`label`, `cluster-only` with a backend). It calls an LLM when API keys are present.

## Review at pin time (2026-12-10)

A scan of the 0.9.129 wheel found no telemetry. Outbound fetches live only in `ingest.py`/`security.py` (the `add <url>` command) and `llm.py` (the LLM backends), none of which the trial calls. After a build it can print a Graphify Cloud upsell to an interactive terminal; it is suppressed for non-TTY runs and by `GRAPHIFY_NO_TIPS=1`, which the wrapper and `npm run graph` set. This was a scan, not a line-by-line audit. Re-scan before moving the pin.

## First measurement on the hub (2026-12-10)

Output size of `graphify query` against a naive `grep -rn` for the same question:

| Question | Graph | grep |
|---|---|---|
| binaural beat mixing | 6.5 KB | 407 KB |
| post kit generation | 6.5 KB | 6.8 KB |
| how the end title is rendered | 16 KB | 14 KB |

So: a large win on broad questions that touch many files, roughly even on narrow ones. The 71x headline is the upstream benchmark's best case, not what the hub should expect on every question.
