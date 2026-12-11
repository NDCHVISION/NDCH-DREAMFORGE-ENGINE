# Graphify in DreamForge: NDCH rules

A code map for Claude sessions working in the hub. It saves tokens when a session needs to find where something lives; it does not change how reels, FREQ, REALMS or MOTICLIPS are made.

## Use

```bash
pip install graphifyy==0.9.129   # once per machine or cloud session (Python 3.10+)
npm run graph                     # build or refresh graphify-out/ (code only, ~11 s, free)
graphify query "how is the binaural bed mixed"
graphify explain "resolveEndTitle"
```

Once `graphify-out/graph.json` exists, the hook in `.claude/settings.json` adds a short note before searches and reads, pointing at the files the graph already knows. Without Graphify installed, or before a build, the hook does nothing.

**Cloud sessions build it themselves.** At session start (`CLAUDE_CODE_REMOTE=true` only), `.claude/hooks/graphify-session.mjs` installs the pin if missing (uv with Python 3.13, else pip) and runs `graphify update .` in a detached background process, logging to `graphify-out/session-build.log`. The session never waits: hints switch on about 30 s in. Local sessions are left alone; on the owner's PC, run `npm run graph` (or `npm.cmd run graph` in PowerShell) after big pulls.

## Rules

- **Code only.** Build with `npm run graph` (`graphify update`). Never run `/graphify` semantic extraction, `graphify label` or `graphify add <url>` on the hub without the owner's yes: they spend tokens or send files out.
- **Never commit `graphify-out/`.** It is git-ignored and rebuilt per session.
- **Advisory, not law.** The graph names files; the hub's own docs (`DIRECTION.md`, `docs/DREAMFORGE_INVARIANTS.md`, each `NDCH_RULES.md`) still decide. Read the real file before editing it.
- **Stale graph:** rerun `npm run graph` after a pull or a large change. If a query names a file that no longer exists, rebuild before trusting it.
- **Pin moves** go through a PR with a re-scan noted in `SOURCE.md`.

## Trial status

Started 2026-12-10 on the hub. Keep, widen (e.g. to SIDEHUSTLE-ENGINE) or remove after a few working sessions, based on whether sessions find code faster and burn less usage. Remove by deleting `.claude/graphify/`, `.claude/hooks/graphify-guard.mjs`, the hook entries in `.claude/settings.json` (PreToolUse and both SessionStart entries), `.claude/hooks/graphify-session.mjs` and the `graph` script.
