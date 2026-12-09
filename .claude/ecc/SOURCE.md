# Source: ECC trial

- Upstream: https://github.com/affaan-m/ECC
- Commit: `4adeee6732a12d1540f49a4d50a38ce8c97f9a53` (pinned 2026-12-08)
- Licence: MIT (see `LICENSE` in this folder).
- Found through an Instagram reel comment the owner shared on 2026-12-08. Trialed on the hub before any wider use.

## What was taken (copied, not installed)

| Piece | Where | Change from upstream |
| --- | --- | --- |
| `code-reviewer`, `typescript-reviewer`, `security-reviewer`, `build-error-resolver` | `.claude/agents/` | `description` narrowed so they run once before a PR, not after every edit ("MUST BE USED for all code changes" removed) |
| `silent-failure-hunter` | `.claude/agents/` | none |
| `security-scan` (AgentShield) | `.claude/skills/security-scan/` | NDCH_RULES.md added: version pin, `.claude/`-only scope |
| `verification-loop` | `.claude/skills/hub-verify/` | rewritten for the hub's own commands and rules |

## What was left out, and why

- **The plugin and `npx ecc-universal` installer.** They add 72 agents, 328 skills and 99 commands. Most are for other stacks (Django, Rust, Kotlin…), would clutter every session, and could clash with the hub's own skills and rules.
- **Hooks** (incl. `delivery-gate`, memory, continuous learning). They run on every tool call or session end; the hub has none and needs none yet.
- **`remotion-video-creation`**: duplicates `remotion-motion-graphics`, which already carries NDCH rules.
- **`short-video-distribution`, `social-publisher`, `crosspost`**: publishing has its own post kit, scheduling rules and owner approval flow.
- **`/astra-review`** (sends diffs to OpenAI) and **`multi-*`** commands (need an extra runtime): not wanted.

## Review at pin time (2026-12-08)

The five agent files were read in full: plain review instructions plus a "prompt defence baseline", no network calls, no telemetry, no instructions to fetch or run anything beyond `tsc`, `eslint` and `npm audit`. AgentShield 1.6.0 was installed with `--ignore-scripts` and run locally. This was a read and a scan, not a line-by-line audit of AgentShield. Re-check before moving either pin.
