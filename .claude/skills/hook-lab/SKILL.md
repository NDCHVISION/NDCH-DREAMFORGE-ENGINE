---
name: hook-lab
description: Write, test and diagnose the first 3 seconds of NDCH reels, REALMS/FREQ cuts and MOTICLIPS. Use when planning a reel's opening, writing hook options or a Trial Reels A/B pair, checking a render's opening before posting, asking why a reel lost viewers early, tearing down a peer reel during research, picking which peer videos are worth studying (outlier scan), turning comments and critiques into reel ideas, running the optional mirror check on a caption or opening line, running the send test on a caption before it is scheduled, or planning a TikTok photo post (two-slide flip, notes list).
license: MIT
metadata:
  origin: Adapted from Ootto-AI/claude-content-skills (MIT) virality, viral-hook-writer, ab-hook-tester, reel-analyzer, comment-mining and hook-mining; sections 8 (outlier scan), 9 (mirror check) and 13 (TikTok photo formats) are hub-written. See SOURCE.md.
---

# Hook lab

Read `NDCH_RULES.md` in this folder first. The hub's rules decide; this skill is the method for meeting them.

Why it exists: NDCH loses most viewers in the first seconds (GROWTH_PLAYBOOK.md: average watch 1 to 16 s on 45 s reels, TikTok drop at 0:01, Shorts 35% stayed). DIRECTION.md rule 35 says frame one must be the most striking image. This skill turns that into checks you can run on a plan and on a finished file.

## 1. The hook doctor: 8 checks on every opening

Run on the plan (seed / `pacing_map`) and again on the render. An opening ships only when all 8 pass.

1. **Frame 0 is already moving.** No fade from black, no empty frame, no establishing hold.
2. **It is not static.** The frames at 0.5 s and 3 s must look clearly different. `hook_frames.sh` measures it (SSIM 0.90 or higher fails).
3. **One dominant subject owns at least 40% of the frame** from frame 1. Small figures in a wide landscape lose the thumb.
4. **Something happens before 3 s** that the eye has not seen before: it breaks, ignites, collapses, rises, collides, transforms. Rule 35's "damn" shot, or its first half.
5. **The line is on screen from frame one** (GROWTH_PLAYBOOK hook rules), 8 words or fewer, caption law size and contrast. The sung or spoken hook starts within 0.5 s.
6. **It works on mute.** Read only the frames and the caption: does a stranger know why to keep watching?
7. **It is about the viewer's life**, a moment they have lived or a plain claim, never the creator's story or an announcement (universal viewer rule).
8. **No abstract-only opening.** A gradient, tunnel, starfield or fog with nothing happening in it is the most common flop frame. Atmosphere is fine once a subject acts inside it.

**Guess test (after the 8 checks).** Show only the first line and frame to someone or some model that has not seen the plan, and ask what it is about. Half a guess is right. No guess: add one piece of context. Certain: hold something back. A number in a hook must be real and ours.

Report it like this:

```
REEL: 0NN TITLE
0.0s  [what is on screen, already moving]
0.5s  [first sung/spoken word, the caption]
1.5s  [the event lands]
3.0s  [how it hands off to the first valley]
CHECKS: 1 ✓ 2 ✓ 3 ✓ 4 ✓ 5 ✓ 6 ✓ 7 ✓ 8 ✓   (any ✗: rewrite before anything else)
```

## 2. Write three openings, different mechanisms

Start from the reel's story shape (DIRECTION.md rule 39, `docs/STORY_SHAPES.md`): the hook is the first point on the fortune line, so it opens a question the close answers and sits below the end card on every non-dark shape.

For each reel, write three openings that pull different levers, not one line reworded. NDCH angles:

- **Lived moment:** the viewer's own situation, mid-action ("You said you'd start Monday.").
- **Plain claim:** a hard line stated flat ("Comfort is a slow leak.").
- **Something breaks:** the event is the hook; the line names it.
- **Contrarian:** turns a common belief over, without preaching.
- **Result first:** open on the end state (the summit, the scar, the finished blade), then show the cost.
- **Taken apart:** open on an object already splitting into labelled layers (free, coded: `code-3d-inserts` exploded-view). The labels carry the argument.
- **Contrast pair:** two states set against each other in the first line, the viewer placed between them ("Comfort or discipline. One of them is choosing for you."). Seen in 4 outliers across 3 channels in the Dec 19, 2026 niche scan (`docs/research/niche-outlier-scan-2026-12-19/`).
- **Count up front:** when the argument has parts, the first line names how many and when they are needed ("On your worst day, remember these three things."). The count must be the real number of beats in the reel. Seen in 3 outliers across 3 channels in the same scan.
- **Strike:** open on a physical hit already landing: a hammer on a glowing billet, a match flaring, a stick on a wet snare (free, coded: `cpp-3d-styles` #7, #78, #571).

- **Danger seen first:** the viewer sees what the figure has not (the rope fraying behind him). The strike still opens the reel; the danger holds the valley after it (`viewer_knows_first`, rule 39).

For each: the frame at 0, 0.5, 1.5 and 3 s, the caption line, the 8 checks. Pick one and say which check it wins on. The other strongest one becomes Trial B.

## 3. A/B pair for Trial Reels

Follow GROWTH_PLAYBOOK.md "Test hooks before posting" for the posting mechanics. This adds the design:

- **One variable.** Only the opening differs (first 1 to 3 s: image, line or cut). Cover, length, caption, sound, time stay identical, or it is two reels, not a test.
- **Different mechanisms.** If A and B pull the same lever, replace one.
- **Hypothesis written first:** what NDCH learns if A wins, and if B wins.
- **Decide on** average watch time as % of length (and 3 s hold where shown), never likes. One result is a hint; act on a pattern that repeats.
- Log both in `posts/instagram/REEL_STATS.md` with the opening named (e.g. `036 TITLE (A: lived)`).

## 4. Why a reel lost viewers (flop read)

1. `bash .claude/skills/hook-lab/hook_frames.sh <render.mp4> /tmp/hook` and look only at the sheet: 0, 0.5, 1, 2, 3 s.
2. Run the 8 checks. Name the first one that fails.
3. Give the one change that would have mattered most, then a rewritten opening that passes all 8.
4. If it is a lesson for every reel, it goes into the hub as a rule (DIRECTION.md / LESSONS file), per the owner's standing ask.

## 5. Peer teardown (research before the concept)

Rule 35 step 5. For a peer reel that clearly works (link, or a file the owner provides), write:

1. **Hook:** frame 0 to 3 s, the on-screen line and sound, and which of the 8 checks it wins on.
2. **Beats:** each beat in order with rough timestamps, what is shown and said.
3. **Pacing:** where it peaks and where it breathes (compare with our peak, mellow, peak map).
4. **Technique:** camera, light, type, transitions; what changes on screen each beat.
5. **Two or three reusable moves.** The technique, never the words, footage or voice.
6. **Our version in one line**, in NDCH's world and voice.

Watch it on the platform itself (the owner's browser). No scrapers, downloaders or private-API tools (GROWTH_PLAYBOOK "Avoid").

## 6. Comment and critique mining

The owner's edge is perfecting what others tried and reading critique comments. With 30 to 100 comments from a peer's top reel or our own (pasted, or read on the page):

1. **Complaints and wishes:** what viewers say is missing or wrong. Tally into the Critiques table in `REEL_STATS.md`, in our words.
2. **Their phrases:** the words viewers use for the feeling. They feed hook lines and captions (as phrasing, not copied comments).
3. **Ideas:** the top repeated wishes as reel concepts, each with an opening from section 2.

Every idea traces to real comments; nothing invented. Monthly, the top three complaints become playbook rules.

## 7. Hook mining (once there is data)

When `REEL_STATS.md` has 10+ logged reels, or there is a list of peer hooks with real view counts, export them to CSV (columns: hook, views) and run:

```bash
python3 -I .claude/skills/hook-lab/mine_hooks.py hooks.csv --top 40
```

It ranks hooks, groups them by pattern and lists the charged words. To make new openings from a proven one: keep the structure, rhythm and tension; swap only the charged words; never reuse a peer line verbatim; a number stays a number and must be ours and true.

## 8. Outlier scan (study the edge of the curve, not the middle)

Rule 35 step 5 starts here: before tearing anything down, pick what to tear down. Almost every video lands in the middle of the view curve; the middle teaches nothing. Study only the videos that beat their own channel by a wide margin, because a 50x spike on a small channel is a stronger signal than a big channel's ordinary upload.

1. **Gather 30 to 200 rows** from the niche (stoic and philosophy reels, motivation, anime edits, ambient and affirmation music, whatever the piece competes with): `channel, views, url, hook`, plus `platform` and `posted` if handy. At least 5 recent uploads per channel, so each has a median. Read the numbers on the platform itself in the owner's browser, or pull them from the official YouTube Data API. No scrapers, downloaders or private-API tools (GROWTH_PLAYBOOK "Avoid").
2. **Run the scan:**

   ```bash
   python3 -I .claude/skills/hook-lab/outlier_scan.py peers.csv            # >= 3x the channel median
   python3 -I .claude/skills/hook-lab/outlier_scan.py peers.csv --min-ratio 5 --min-pctile 90
   ```

   It writes `peers.outliers.csv` with each row's ratio to its channel median and its percentile in the sheet.
3. **Tear down each outlier with section 5**, and add one line the reel called out: **where viewers leave**. For our own reels, read it off the retention graph (YouTube Studio, Instagram insights); for a peer, name the second where the energy dips. Then name the **template underneath**: the structure that would still work with a different subject.
   **Read them side by side, 5 or 6 at once, most from outside our niche but watched by the same kind of person.** One hit has some parts that mattered and some that were luck; only a row of them shows which parts they share. For each, note the topic, the angle, who it was made for, the title and cover, and the opening. (Pierre François, X, Dec 22, 2026.)
4. **Keep only what repeats.** A move that shows up in three or more outliers becomes a candidate rule (DIRECTION.md / LESSONS file, per the owner's standing ask). A move seen once is a note in the reel's research, not a rule.
5. **Feed the hooks to section 7.** The outliers' opening lines, with their real view counts, are the CSV `mine_hooks.py` wants.

Save the sheet and the teardown with the reel's research (e.g. `docs/research/<reel>/`), so later reels can reuse the scan.


## 9. Mirror check (optional pass on a line)

An option, not a gate: use it when an opening line or a caption's first line reads like a topic instead of a moment. A hook names a topic ("Faith feels like falling"); a mirror names the moment the viewer is in, so they think "that's me" within 3 seconds. It sharpens check 7 (about the viewer's life); it never overrides the 8 checks, the caption formats or the voice rules.

Three ways to turn a topic into a mirror:

1. **Swap the outcome for the obstacle:** "You don't need another ___. You need one that ___."
   e.g. "You don't need another 5am alarm. You need a reason that gets you up before it rings."
2. **Name the feeling they won't admit:** "You ___, so why does ___ still ___?"
   e.g. "You quit the safe thing, so why does every morning still feel like falling?"
3. **Use their real week:** "You somehow found time to ___, but you haven't ___."
   e.g. "Three different people called you too much this year, and you're starting to agree."

How to run it:

1. Write the current line and one mirror per method (three options).
2. Read each as a stranger mid-scroll. If they would not say "that's me" within 3 seconds, add one more real, concrete detail (a time, a count, a person, an object), never a vaguer word. Concrete and true, never invented statistics.
3. Keep the NDCH voice: dark, gritty, plain. No em dashes, no promises, no "the noise" or "the work". The mirror is the viewer's moment, never the creator's story.
4. Where it goes: the on-screen line from frame one (section 1, check 5) matters most. On Instagram the "<no.> | <TITLE>" line comes first, so the mirror is the caption's second line. TikTok's one line from the reel can be the mirror. The first comment can use the same method as a question.
5. Already-posted captions: do not rewrite live posts for this; use it on the next ones.

Source: an Instagram reel the owner shared on 2026-12-15 (@hilzuckerman, https://www.instagram.com/reel/DgYhIqDt5xR/, "Stop writing hooks. Start writing mirrors"). Method only, rewritten in NDCH's voice; her "comment MIRROR" DM funnel is left out (see NDCH_RULES.md, not selling reels).

## 10. Copy lint (every caption, before it is scheduled)

The written half of the polish check. `npm run copy:lint` reads every draft post kit and blocks em dashes, invisible characters, "noise" and "the work"; `validatePost` (and so `npm test`) blocks the same in drafts, and the release gate's `caption-copy` check blocks them in burned-in captions. It also warns on stock AI wording ("unlock", "embark on", "follow for more"...) from a trimmed slop lexicon (`config/copy-lint/slop.json`, see its SOURCE.md). Warnings are prompts to rewrite in NDCH's voice, never automatic: code fixes only dashes and invisible characters (`--fix`), never wording. Any text file or .srt works too: `npm run copy:lint -- path/to/caption.txt`.

## 11. Send test (every caption and opening, before it is scheduled)

Finish this sentence for the post: *someone sends this to ___ because ___.* Name a person, not an audience ("his brother who quit the gym in March", not "people who need motivation"). If it can't be finished, the post is only quotable; rewrite the opening line or the caption's first line until it can. Shares and sends weigh far more than likes on X, Instagram and TikTok (GROWTH_PLAYBOOK "Made to be sent"). Same voice rules as section 9: the viewer's moment, never the creator's story.

Source: Max Levoshin's X Article (Dec 2026), see `docs/X_PLAYBOOK.md`.

## 12. Iceberg cut (every script, before it goes to Gemini)

If the picture already says it, the voice doesn't. From DIRECTION.md rule 39, point 9.

1. Put each spoken line beside its shot's `visual`.
2. Mark every line that only describes the shot, and every line that explains what the viewer should feel or learn.
3. Cut it, or replace it with what the picture can't show: the thought, the cost, the time that passed.
4. Read what is left to someone who has never seen the series. If they can't follow it, put back the plainest line. Rule 38 (cold viewer) wins over a clever gap.

e.g. over a man laying planks across a chasm: "He builds the bridge one plank at a time" repeats the shot. "Nobody is waiting on the other side" doesn't.

## 13. TikTok photo formats (on trial from Dec 30, 2026)

Two short photo-post shapes, beside our 5 to 10-slide art carousels. An option, not a gate. First pieces: `art/anechoic-flip/README.md`.

**A. Two-slide flip.** Slide 1 is a complete, ordinary line. Slide 2 is the same frame with one thing changed, and it turns the line over. Stop there.

- One object, one camera, one change. Make slide 2 by editing slide 1, then give both the identical scale, crop and text position, so the swipe reads as one shot.
- Slide 2 must add a cost or a decision, never describe the picture. "Then you stopped." only says what the bell did (8.2). "Then you let them be wrong about you." says what it cost (9.6).
- Cover slide 2 with your hand. If slide 1 already gives the turn away, rewrite it.
- 8 words or fewer a slide. The emblem is part of the object.
- If the object swings, falls or pulls, whatever holds it must move with it: a swinging bell needs a leaning chain. Sparks and dust start at the point of impact.
- For an object that must match across slides, model it once in Blender and pose it twice (`art/anechoic-flip/blender/bell.py`). Two generated stills never matched closely enough.
- Both Astra and Gemini see the finished pair. Astra passed the first flip at 9.3 with a dead-straight chain; Gemini caught it.

**B. Notes list.** Slide 1 is a plain one-line confession. Then one topic per slide, 5 to 6 short items, set like a phone note. It earns saves, so every item must be something a person could tick off or recognise from their own week.

- Read slide 1 as a stranger in a bad week. Anything that could pass for a goodbye is out: "I need to disappear for a while." was replaced for that reason.
- It is our own plain list design. Don't copy a phone maker's app screen, and don't present it as a real person's private note.

**Both.** 1080x1920. Keep text and object clear of the top bar, the right-hand buttons and the caption. Captions follow the artifact format in `posts/README.md`; wording goes through Astra 6.3; AI label on.

**Not for NDCH:** made-up text chats, screenshots or numbers shown as proof, AI people in a before and after shown as real, and dares aimed at a partner.

**Reading the trial.** Two of each is a first reading only. Compare shares and saves per view at 7 days with our earlier photo posts. Keep or drop a format only at the bar in `docs/CADENCE_AND_TREND_RULES.md` rule 5 (10 posts or 3 weeks of data). Photo posts use open slots; they never push a reel, and rule 4 (one upload per account per day) holds.
