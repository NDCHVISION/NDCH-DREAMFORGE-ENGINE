# Instructions for any AI assistant working in this repo

This file is for Codex, Cursor, Copilot, Gemini, ChatGPT, Claude, Claude Duet, Dot and any other assistant. It is a map, not the rulebook: the rules live in the files it points to, and those files win if anything here disagrees.

This repo is **the hub** (NDCH DreamForge Engine). It makes every NDCH reel, FREQ, REALMS, MOTICLIPS, THE RECALL and art post, and holds their post copy, covers, music records and lessons.

## 1. Before you suggest or start anything

- **Read `brain/` first.** Six short files: who NDCH is, who watches, what we offer, the voice, what we believe and what has failed. Start at `brain/start-here.md`. Suggest changes by pull request only.
- **Check it isn't already done.** Read the relevant plan, log or post kit first (`posts/`, `freq/CALENDAR.md`, `docs/moticlips/RELEASE_PLAN.md`, `docs/PIPELINE_CHANGELOG.md`, the series' own folder). Don't propose work that has already shipped.
- **Facts come from files, never memory.** Style ids, numbering, durations, voices and schedules are read from the hub (`engine/viral-reel-engine.json`, `docs/NUMBERING.md`, `docs/EXPRESS.md`, `posts/`).
- **Two numbers per reel.** The posted number (public) and the engine number (file names, `reel_id`) differ. `docs/NUMBERING.md` maps them. Say the posted number to the owner. A newer edition of the same piece keeps its number and adds **II** (same file, "Editions").

## 2. How changes land

- **`main` changes only by pull request.** Another session reviews; the owner merges. Never push to `main`.
- **Before every PR:** run the `hub-verify` skill (`.claude/skills/hub-verify/SKILL.md`): `npm test`, `npm run typecheck`, `npm run lint`, the secrets grep, and the diff check. Paste its report in the PR.
- **Never commit an MP4 or WAV over 50 MB.** Finished renders go on GitHub releases (e.g. `realms-<NNN>`).
- **Never commit a key.** Secrets live in `.env` (git-ignored) and repo secrets. This repo is public.
- **Keep a run record** for any piece that takes more than one session: `runs/<slug>.json` (`runs/README.md`). Read it before you start (`npm run record -- show <slug>`). Update it before you stop: what is confirmed and the proof, what was rejected and why, what is next.
- **Look before you retry anything outside the repo** (a post, an upload, a schedule). Log it `submitted` before you press the button. If it fails or times out, check the platform first; `npm run record` refuses a second send until someone has looked.
- **Mark steps done** in the plan you worked from, with the date and proof (commit, release tag, live link), in the same PR.
- **Lessons become rules.** What a reel taught goes into `docs/LESSONS_*.md` and, if it should bind later work, into `DIRECTION.md` with a number and a test where possible.

## 3. The rulebook (read before working on that area)

| Area | File |
| --- | --- |
| Reel direction, numbered rules 4 to 47 (light and movement, presence, framing, AMEA, first two seconds, Gemini review, release gate, cold viewer, story shapes, second check, pickups, plan review, directing the cut, what makes it a 9, comparisons run both ways round) | `DIRECTION.md` |
| Laws that never change | `docs/DREAMFORGE_INVARIANTS.md` |
| Camera, captions, transitions, loops | `CAMERA.md`, `CAPTIONS.md`, `TRANSITIONS.md`, `LOOPING.md` |
| Planning a reel as a scene, not five clips (rule 44, on trial from 038) | `docs/FILM_COVERAGE.md` |
| Brand summary for any assistant | `brain/` |
| What to make next (70/20/10 mix), spacing, weekly check | `docs/CADENCE_AND_TREND_RULES.md` |
| Growth, hooks, Instagram, commenting on other accounts | `GROWTH_PLAYBOOK.md`, `INSTAGRAM_PLAYBOOK.md`, `docs/COMMENT_ROUTINE.md`, `.claude/skills/hook-lab/` |
| FREQ and REALMS | `FREQ_AUDIO.md`, `FREQ_COVERS.md`, `CIRCUIT_QUALITY.md`, `freq/`, `realms/` |
| Post copy for every platform, scheduling, hashtags, location tags | `posts/README.md` (source of truth) |
| Profile note lines and sending new reels to friends | `posts/SENDING.md`, `npm run note` |
| Covers | `docs/COVER_SPEC.md`, `docs/covers/`, `assets/covers/README.md` and the series READMEs under it |
| Out of Runway credits, free routes | `docs/OUT_OF_CREDITS.md`, `free-gen/` |
| One broken beat in a finished cut (pickups, rule 41) | `docs/PICKUP_LANE.md`, `npm run pickup` |
| Raw footage to a finished cut, free; how a cut compares with our best reels | `docs/FREE_EDIT.md`, `npm run edit`, `npm run style` |
| The reasoning standard for any model writing a reel | `docs/AMEA_v2.md` (DIRECTION.md rule 34) |
| Skills (Gemini review, hook-lab, cinetic, code-3d-inserts, cpp-3d-styles, nano-video on trial, and more) | `.claude/skills/` |

## 4. Owner rules that apply everywhere

These hold for every NDCH-family output. Most are enforced in code; don't weaken a check to get something through. Fix the work instead.

- **Polished or private.** Nothing goes public until it passes its machine gates (`npm run release:gate`, `freq:qc`, `realms:qc`, `v2:qc`) and the Gemini review (rule 36). If you can't check it, keep it private and say why. If Gemini fails twice for you, hand the owner the file and the finished prompt and let him run it (rule 36).
- **Always ask what makes it a 9** (owner, Dec 29, 2026; `DIRECTION.md` rule 44). Every review of a plan, video, cover, symbol or line of copy ends with that question, and the answer is fixed first. Anything shown to him below 9 carries its score and the route to a 9. Every remake is also asked what would make it a 10 and highly viral for free (`docs/FREE_TEN.md`).
- **Renders:** H.264 1080p at 10 Mbps+ (or CRF 18 or lower), audio -14 ±1 LUFS, true peak -1 dBTP or lower. Reels open on the strongest moment from frame one and loop the last frame into the first.
- **Copy voice:** dark, gritty, motivational. Never bright or cheery, no AI filler. No em dashes, no heart emojis (use 💪), never "the noise" or "the work" as crutches, no cadence promises ("every week", "every Monday"). `npm run copy:lint` checks it.
- **Wording goes through Astra** (owner, Dec 27, 2026): any wording an audience will read or hear that you write or change is confirmed in ChatGPT Astra 6.3 before it is used. That covers titles, captions, descriptions, first comments and replies, bios and notes, on-screen text, cover and thumbnail text, scripts and voice lines, on every platform.
  - Give Astra the line, where it goes, who reads it and the copy rules above. Ask for a score, what reads rough, and smoother options. Keep the version that reads smoothest and still obeys every rule here; Astra never overrides a hub rule or the owner.
  - Record it in the kit or PR: "Astra 6.3, <date>, <score>".
  - Posting a line exactly as already approved needs no second pass. Fixing a typo doesn't either.
  - **Approved but never scored:** a line approved before Dec 27, 2026 with no Astra score on file gets checked before it goes out or is handed to the owner to paste (owner, Dec 29, 2026).
  - If Astra can't be reached, keep the approved wording, or hold the new line as a draft and say so. Don't publish it unchecked.
- **Every post also goes on X** (@ndch_vision), the same day as Instagram. Don't forget it: the kit needs `platforms.x` and `schedule.x`, and `posts/POST_KIT.md` opens with a list of posts still missing X. See `docs/X_PLAYBOOK.md`.
- **Every post** gets hashtags where the platform allows, a landmark location tag, and its first comment within a minute of going live. Clips say where the full version is on YouTube, with the link.
- **First comments** (owner, Dec 26, 2026: the old ones read like riddles): one question, about 10 words, understood in one read, that someone can answer in one line from their own life. No riddles, no repeating the video's metaphor. Run a batch through ChatGPT Astra 6.3 before it goes in the kits. Good: "What bad luck saved you?" Weak: "What did you keep that cut you to carry?"
- **Every cover and thumbnail carries the NDCH logo.** No exceptions, on every channel.
- **Every video file uploaded to YouTube gets a descriptive file name** (e.g. `031_SAME_IRON_ndch_reel.mp4`), never an id or `final_v2.mp4`.
- **On screen:** diverse casting; people move with purpose (walking, running, training), never dancing or soft poses (rule 5).
- **Schedule early, never day-of.** See `posts/README.md`.
- **The Instagram note is never empty, and new reels go out by DM** (owner, Dec 28, 2026). The note line changes every 2 days, and each numbered reel is sent to friends on TikTok and Instagram the evening it goes live, at most two sends in seven days. Follow `posts/SENDING.md`. Never put recipients' names or handles in this repo.
- **One Instagram page, one look per series** (owner, Dec 29, 2026). No separate FREQ or REALMS page, no new single stills, and a five-slide companion carousel about 10 days after each numbered reel from 034. Covers, highlights and pins: `INSTAGRAM_PLAYBOOK.md`, Page rules.
- **Real comments, never bots** (owner, Dec 28, 2026). No tool likes, follows, comments on other accounts' posts or DMs strangers for us (first comments on our own posts and `posts/SENDING.md` stay as they are). Reach comes from about 10 minutes a day of real comments on chosen accounts: a daily run finds safe posts (nothing controversial), drafts on brand and clears each line with Astra 6.3 at 9 or better; the owner's yes sends them. Follow `docs/COMMENT_ROUTINE.md`.
- After an Instagram reel scheduled in Meta Business Suite goes live, open it on instagram.com as @ndchvision, choose Edit, and check two things Meta does not carry over: the location (seen missing on AXIOM, 034 and MOTICLIPS 002 in Dec 2026) and the AI label (Meta's composer has no switch for it). Add both, save, and reload the post to confirm them.
- **Ask before you spend.** Runway, paid generations and posting need the owner's yes. Reversible creative choices don't: make the best call and state it in one line.
- **Pickups are the agent's job, not the owner's.** When a review, gate or the owner points at one stretch of a finished cut (6 s or less), the agent working that render runs the pickup lane itself, start to finish, on the free routes (`.claude/skills/pickup-lane/`, rule 41): no asking first, no handing the owner commands. Ask only before a paid route, with the prompt shown. Regenerating a whole clip over a short stretch needs a written reason. Log every pickup in the trial log in `docs/PICKUP_LANE.md`.

## 5. Keep out of this public repo

- **The B line** (books and printables). Its files, names and listings live in the private repo `NDCHVISION/NDCH-B-LINE`. See `docs/LIBRARY.md`. Call it "the B line" here.
- **The owner's medical identity.** NDCH is kept separate from it; keep medical imagery and credentials out of NDCH work.
- **How the automation works**, on anything public-facing (site, captions, bios).
- **Mixamo files** stay in the yt-freq channel's files (`freq/mixamo/` there), never here.
- **No scrapers.** The hub's no-scrapers rule protects the brand accounts.
- **No engagement bots.** See section 4 and `docs/COMMENT_ROUTINE.md`.

## 6. Commands

```bash
npm ci                 # install
npm test               # unit tests (about 70 s)
npm run typecheck
npm run lint
npm run copy:lint      # wording rules on post copy
npm run posts -- 031   # pull up one reel's copy on every platform
npm run release:gate   # final-file checks before a reel is released (--verify <report.json>: is this the file that passed?)
npm run flash:check -- film.mp4   # no more than three flashes in a second (rule 46)
npm run record -- show 038_TITLE   # where a piece stands, what was rejected, what went out
npm run review:plan   # Gemini reviews the plan before anything is made (rule 42)
npm run review:gemini  # Gemini watches and grades a render (rule 36)
npm run review:compare # is the new cut really better? both orders, or it's a tie (rule 45; -- --prompt for the wording)
```

Node 20+, `ffmpeg` and `ffprobe` on PATH. Setup and env vars: `README.md`.

## 7. Review guidelines (Codex code review and any PR reviewer)

Flag as P0 or P1 when a PR:

- loosens a gate: raises or lowers a limit in `lib/release-gate.ts`, `lib/caption-law.ts`, `lib/copy-lint.ts`, `scripts/*-qc.ts` or their tests in the lenient direction, or turns a failure into a note or waiver without a reason in the seed;
- commits a key, token or `.env` value, or an MP4/WAV over 50 MB (this repo is public);
- adds B line files or names, the owner's medical identity, Mixamo files, or a scraper;
- changes render specs below H.264 1080p 10 Mbps+ (or CRF 18 or lower), -14 ±1 LUFS, true peak -1 dBTP or lower;
- adds post copy with an em dash, a heart emoji, a cadence promise, or "the noise" / "the work" as filler;
- exposes a secret to a `pull_request` workflow (secrets belong only in `workflow_dispatch` or same-repo jobs).

Leave formatting and lint to CI. Plan for GPT-6.3 Astra and Codex in this repo: `docs/ASTRA_PLAN.md`.
