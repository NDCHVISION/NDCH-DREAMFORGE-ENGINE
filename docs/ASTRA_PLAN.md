# GPT-6.3 Astra in the hub: plan

Owner asked 2026-12-19: what GPT-6.3 Astra (OpenAI, released 2026-12-11) can do for NDCH, and how to use it and
ChatGPT's agents (Codex) inside GitHub. Companion plan for the Finance/Tech/Luxury Shorts:
`NDCHVISION/SIDEHUSTLE-ENGINE` `docs/ASTRA_PLAN.md`.

Mark each step `[x]` with the date and proof (commit, PR, run link) when done. `[~]` = partial.

## What Astra is, in one paragraph

OpenAI's flagship model (API id `gpt-6.3-astra`, in ChatGPT and Codex on paid plans). New: it takes video
and audio in directly (the `video_read` tool in the Responses API) instead of stills plus a transcript, and a
persistent mode in Codex and the Responses API lets one task run for hours. It does **not** generate video.
Runway, Higgsfield and the code-render routes stay as they are. API price at launch: $8 / M input tokens,
$40 / M output tokens; video is billed by the frames it actually reads.

## Where it fits (read before building anything)

The hub already has a model that watches and listens: the Gemini review (DIRECTION.md rule 36,
`lib/gemini-review.ts`, `.github/workflows/gemini-review.yml`). The Gemini trial
(`docs/GEMINI_REVIEW_TRIAL_2026-12-13.md`) showed scores don't predict views, but findings are consistent
and checkable, and recurring findings became the rule 37 release gate. So Astra is **not** a replacement
and not a new score. It is a second, independent reviewer, and its value is measured the same way: does it
catch faults that change what gets posted?

Rules that still bind it: Astra never overrides a hub rule, the concept or the owner's approval (rule 36);
no scrapers (only the owner's renders or files the owner supplies); ask before spending; nothing public
until the gates pass. When Astra (or Codex) finds a fault in one stretch of 6 s or less, the fix is a pickup
(rule 41, `docs/PICKUP_LANE.md`, "For agents"), run by the agent, not a full regeneration.

## Phase 0: free, no API key (this week)

- [ ] **Turn on Codex code review for this repo.** Owner action: Codex settings > Code review > this repo,
      and Automatic reviews on. Codex then reviews every PR and reads the "Review guidelines" section in
      `AGENTS.md` (added with this plan). `@codex review` in a PR comment asks for one by hand;
      `@codex security review` checks for leaked keys and risky changes, which matters because this repo is
      public. Covered by the ChatGPT plan, no API cost.
- [~] **Astra blind trial in ChatGPT** (round 1 run 2026-12-19 on 3 of 5 reels, results in `docs/ASTRA_REVIEW_TRIAL_KIT.md`; 020, 021 and the posted 023/025 files still to run), mirroring the Gemini trial so the two are directly comparable:
      same 5 reels (023 AXIOM, 020 SECOND MOVE, 031 SAME IRON, 021 FAITH, 025 PARALLAX), same rubric
      (`rubricFor('reel')` in `lib/gemini-review.ts`), one reel per message, views hidden. Record in
      `docs/ASTRA_REVIEW_TRIAL_<date>.md` with three columns per reel: found by both, Gemini only, Astra only.
      Then check each "only" finding against the file (`npm run release:gate`, cinetic, eyes) and mark it
      real or false.
- [ ] **Decision**, written into the trial doc: Astra earns an automated slot only if its real, Astra-only
      findings would have changed at least one of the five reels. Otherwise stop here.

## Phase 1: if the trial earns it

- [ ] **Jury review** (`lib/astra-review.ts`, `.github/workflows/astra-review.yml`). Same inputs as the
      Gemini workflow (release tag, asset, title, kind, round), same rubric function, Responses API with
      `video_read` (server execution), structured JSON output in the Gemini report's shape. A `jury` step
      merges both reports into `reviews/<SLUG>/round-<N>.jury.md`:
  - **Both flag it** at overlapping timestamps: high confidence, fix it.
  - **One model only**: Claude triages against the file, as rule 36 already says.
  - Never a score gate (the trial showed scores don't predict views).
- [ ] **Recurring jury findings become rule 37 checks.** Rule 37 already says this; the jury makes the
      evidence stronger because two models agree.
- Secret: `OPENAI_API_KEY` as a repo secret, used only by `workflow_dispatch` workflows (never on
  `pull_request`, since this repo is public and fork PRs must not reach the key).

## Phase 2: agents in GitHub (Codex cloud, codex-action, persistent mode)

- [ ] **Gate guard.** A `codex-action` workflow on PRs that touch `DIRECTION.md`, `lib/release-gate.ts`,
      `release-gate.test.ts`, `lib/caption-law.ts`, `lib/copy-lint.ts` or `scripts/*-qc.ts`. Prompt file in
      `.github/codex/prompts/gate-guard.md`: "Does this PR loosen any threshold or turn a hold into a note?"
      Posts a warning comment if so. Rule 37 says limits are tightened on purpose, never loosened to get one
      reel out; this makes that machine-checked instead of remembered. Runs on the PR diff only (no video,
      no key exposure beyond the action's own drop-sudo sandbox; same-repo branches only).
- [ ] **Lessons miner (persistent mode, monthly).** A Codex cloud task, started from ChatGPT/Codex on this
      repo: read every `reviews/*/round-*.json` and `docs/LESSONS_*.md`, cluster findings that keep coming
      back, and open one PR proposing new release-gate checks with tests, or tightened limits where every
      recent reel already passes with margin. The owner merges or closes. This automates the second half of
      rule 37.
- [ ] **Audio-aware teardowns for hook-lab.** hook-lab section 5 and cinetic already tear down peer reels
      frame by frame. Astra adds what they can't hear: where the beat drops against the cut, when the voice
      lands against the first frame, which sound carries the hook. Owner-supplied files only (no scrapers).
      Output goes in `docs/research/<reel>/` as hook-lab already specifies.
- [ ] **Transition QC against TRANSITIONS.md.** Each transition is meant to fit its moment (owner rule).
      Astra watches every cut in a render and reports any that land off the beat or read as a default hard
      cut, with timestamps. Added to the jury rubric, not a new gate, until it proves itself.

## What it will not do

- Generate video, covers or music. Those routes are unchanged.
- Publish, schedule or spend. Every workflow here is read-only on the channels.
- Write NDCH copy unchecked. Its predecessor was criticised for writing quality; copy keeps going through
  `npm run copy:lint` and the owner's reference style.

## Change log

- 2026-12-19: ChatGPT agent briefs indexed in `docs/chatgpt-agents/README.md` (FREQ fresh eyes, subreddit rules, Ledger cover); Codex code review noted as covering the gate-guard job for free.
- 2026-12-19: plan written; Review guidelines added to `AGENTS.md` for Codex code review.
- 2026-12-19: trial kit written (`docs/ASTRA_REVIEW_TRIAL_KIT.md`), with the decision rule fixed before results.
- 2026-12-19: trial round 1 (3 of 5 reels). Astra found a real, published caption-to-voice lag in 031 SAME IRON that Gemini missed; provisional pass on criterion 1.
- 2026-12-22: Astra's SAME IRON finding became a gate check: `caption-sync` now also tests each cue's start against its first spoken word (0.3 s). Audit of posted 031 to 037: `docs/CAPTION_SYNC_AUDIT_2026-12-22.md`.
