---
name: hub-verify
description: Run DreamForge's pre-PR verification (tests, typecheck, lint, secrets grep, AgentShield, diff review) and write a PASS/FAIL report. Use before opening any PR on the hub, after code changes, or when another session asks for a second check.
license: MIT
metadata:
  origin: Adapted from ECC verification-loop (affaan-m/ECC, MIT). See .claude/ecc/SOURCE.md.
---

# Hub verify

The hub's own quality gate, run before every PR. Changes reach `main` only by PR, reviewed by a second session and merged by the owner; this report goes in the PR description so the reviewer starts from evidence.

This checks code. It does not replace the release checks on renders (`npm run freq:qc`, `npm run realms:qc`, `npm run v2:qc`, `CIRCUIT_QUALITY.md`). Run those on the exact upload file when a PR ships a render. For Express reels from 042, the workflow's release gate (rule 37, `npm run release:gate`) must pass or be waived with a reason. Then run `gemini-review` (DIRECTION.md rule 36) on the same file and put its verdict and cost in the PR.

## Phases

Run from the repo root. Stop and fix at the first FAIL before moving on.

```bash
set -o pipefail
npm ci --ignore-scripts --no-audit --no-fund   # only if node_modules is missing or stale
npm test 2>&1 | tail -15                        # 1. unit tests (tsx --test, ~70 s)
npm run typecheck 2>&1 | sed -n '1,30p'        # 2. types
npm run lint 2>&1 | sed -n '1,30p'             # 3. lint
```

4. **Secrets.** Nothing that looks like a key outside `.env` (git-ignored):

```bash
git grep -nIE '(sk-[A-Za-z0-9]{20,}|ghp_[A-Za-z0-9]{30,}|github_pat_|hf_[A-Za-z0-9]{30,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY)' -- ':!package-lock.json' ':!.claude/skills/hub-verify/SKILL.md'
```

Any hit is a FAIL. Rotate the key (Runway, ElevenLabs, Hugging Face, GitHub) before anything else; deleting the line does not un-leak it.

5. **Claude config.** If the PR touches `.claude/`, run the `security-scan` skill on `.claude/` only. Scanning the whole repo reports ~146 "Azure storage key" criticals: those are `sha512-` integrity hashes in `package-lock.json`, not keys. Ignore that pattern there.

6. **Workflows.** If the PR touches `.github/workflows/`: pass `inputs.*` and `github.event.*` to shell through `env:`, never as `${{ }}` inside `run:`; give each workflow a `permissions:` block with the least it needs.

7. **Diff.** `git diff --stat origin/main...HEAD`. Check every file for unintended changes, and that no MP4 or WAV over 50 MB is committed (renders go on releases).

8. **Review agents.** Run `typescript-reviewer` and `silent-failure-hunter` on the diff when it touches `.ts`/`.js`; add `security-reviewer` when it touches workflows, API clients or secrets. Their findings are suggestions: fix what is real, say in the PR what you rejected and why.

## Report

```
HUB VERIFY
==========
Tests:      PASS/FAIL (pass/total, skipped)
Types:      PASS/FAIL
Lint:       PASS/FAIL
Secrets:    PASS/FAIL
Config:     PASS/FAIL/NOT APPLICABLE (AgentShield grade)
Workflows:  PASS/FAIL/NOT APPLICABLE
Diff:       N files; large media: none / list
Agents:     findings fixed / rejected (one line each)
Overall:    READY / NOT READY for review
```
