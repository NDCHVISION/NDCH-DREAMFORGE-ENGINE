# security-scan in DreamForge: NDCH rules

Read this before the upstream instructions. Where they differ, this file wins.

- **Pin the version.** Run `npx --yes ecc-agentshield@1.6.0 scan --path .claude`. Never `npm install -g`, and never an unpinned `npx ecc-agentshield`. Move the pin only after re-reading the release.
- **Scan `.claude/` only.** A whole-repo scan flags the `sha512-` integrity hashes in `package-lock.json` as ~146 "Azure storage account key" criticals. They are not keys.
- **No `--fix` without the owner's yes.** Auto-fix rewrites config; show the findings first.
- Baseline on 2026-12-08 (`.claude/` with the ECC trial added): grade A (98/100). The two mediums are size flags on `code-reviewer.md` and `typescript-reviewer.md` (long files); both were read in full and checked for hidden characters, nothing found. A new finding on a PR is something to explain in the PR.
