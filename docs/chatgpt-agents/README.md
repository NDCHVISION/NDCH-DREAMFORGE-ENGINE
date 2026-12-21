# ChatGPT agent briefs: index

Owner asked 2026-12-19 for paste-ready tasks that ChatGPT agents can run, with GPT-6.3 Astra advised where it fits.
Each brief says which ChatGPT mode to use, what to paste, and where the result goes back. Mark a row `[x]` with
the date and proof when it is done.

## When to pick Astra

GPT-6.3 Astra (ChatGPT and Codex, paid plans, since 2026-12-11) takes video and audio in directly, and Codex adds a
persistent mode for long tasks. So:

- **Use Astra** for anything that has to watch or listen to a render: review trials, fresh-eyes checks.
- **Don't need Astra** for image making (covers come from ChatGPT's image flow), for web research (the owner's
  research pick is Perplexity; ChatGPT agent mode also works), or for clicking through websites (agent mode).
- Astra never generates video, covers or music, and never overrides a hub rule or the owner's approval (rule 36).
- When a review finds a fault in one stretch of 6 s or less, report it with the start and end seconds, so the
  agent fixing the render can run a pickup on exactly that window (rule 41, `docs/PICKUP_LANE.md`).

## Briefs

| | Task | Mode | Astra? | Brief |
|---|---|---|---|---|
| [ ] | Reel review blind trial, 5 reels vs the Gemini trial | ChatGPT chat | **Yes** | `docs/ASTRA_REVIEW_TRIAL_KIT.md` (already written) |
| [ ] | FREQ fresh-eyes check (001, 003, 004, 005 Shorts and covers) | ChatGPT chat | **Yes** | `FREQ_FRESH_EYES.md` |
| [ ] | Subreddit rules check for the off-site plan | Perplexity, or ChatGPT agent mode / deep research | No | `REDDIT_RULES_RESEARCH.md` |
| [ ] | NDCH LEDGER Facebook cover through the 9.3+ loop | ChatGPT images | No | `LEDGER_FACEBOOK_COVER.md` |
| [ ] | Shorts swipe-away trial (Finance, Tech, Luxury) | ChatGPT chat | **Yes** | SIDEHUSTLE-ENGINE `docs/ASTRA_SHORTS_TRIAL_KIT.md` |
| [ ] | Book line and shop tasks | see their private repos | | `docs/LIBRARY.md` points to them |

## Owner switches (one minute each, no agent needed)

- [ ] **Codex code review on**, in this repo and SIDEHUSTLE-ENGINE: Codex settings > Code review > pick the repo >
      Automatic reviews on. Free on the ChatGPT plan. Both repos already carry "Review guidelines" in `AGENTS.md`
      (gate loosening, leaked keys, B line names, render specs, banned copy), so this also does the
      "gate guard" job in `ASTRA_PLAN.md` Phase 2 at no API cost. Build the paid codex-action gate guard only if
      Codex review misses a real loosening.
- [ ] **Pin ENTRY 001 and 002** on @ndch.ledger (open in `docs/ndch-ledger/PLAN.md` since Dec 15).

## Not yet

- **Lessons miner (Codex persistent mode).** Needs material to mine: `reviews/<SLUG>/round-*.json` does not exist
  yet and there is one `docs/LESSONS_*.md`. Start it once 5 or more reels have Gemini or Astra review rounds saved.
- **Astra jury workflow (API).** Only if the blind trial earns it (decision rule in the trial kit). Needs
  `OPENAI_API_KEY` and the owner's yes on spend.

## Rules every brief carries

- The agent never posts, schedules, buys or spends. It reports; Claude or the owner acts.
- No passwords typed by the agent; the owner signs in.
- Results come back as text or a file the owner hands to Claude, who commits them here by pull request.
- NDCH copy: no em dashes, no heart emojis (💪), no cadence promises, no "the noise" / "the work".
