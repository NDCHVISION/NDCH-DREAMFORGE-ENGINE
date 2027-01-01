---
name: gemini-review
description: Have Gemini 4 Neon watch and listen to a finished NDCH render and grade it against the house standard with timestamped findings, then fix, re-render and re-review in a loop (max 3 rounds). Use after every render that will be published (reels, Shorts, MOTICLIPS, THE RECALL, FREQ, REALMS, long-form), when the owner asks to "check", "review" or "polish" a video, or before a render's PR is opened.
license: MIT
metadata:
  origin: Hub-written (Dec 13, 2026). The idea, Claude builds in code and Gemini critiques the video in a loop, comes from a creator walkthrough the owner shared; the code, rubric and rules are the hub's own.
---

# Gemini review

Claude makes the video in code but cannot watch it with its sound. Gemini 4 Neon takes video and audio together as input. This skill closes the loop: Gemini watches the exact upload file, grades it against the hub's rules, and gives timestamped fixes; Claude decides which are real, fixes them, re-renders, and Gemini checks again.

It sits **after** the machine gates, not instead of them. Run the kind's own QC first (`npm run freq:qc`, `npm run realms:qc`, `npm run v2:qc`, `python3 scripts/motion_profile.py`, `CIRCUIT_QUALITY.md`, hook-lab's `hook_frames.sh`). Gemini covers what they can't measure: does it read, does it flow, does anything look or sound wrong.

## Run it

```bash
# local or cloud session: GEMINI_API_KEY in .env (paid tier; gemini-4-neon is not on the free tier)
npm run review:gemini -- <render.mp4> --kind reel --title "031 SAME IRON"            # round 1
npm run review:gemini -- <render_v2.mp4> --kind reel --title "031 SAME IRON" --round 2 # reads round-1.json itself
npm run review:gemini -- <render.mp4> --kind reel --title "031 SAME IRON" --dry-run    # machine checks + prompt, no key, no cost
```

Without an API key: paste the reel's `youtube.com/watch?v=<id>` link (Shorts links are sometimes refused) or upload the file into the Gemini app with the Neon model and the rubric from `lib/gemini-review.ts`. Use the findings, not the score: the 2026-12-13 trial (docs/GEMINI_REVIEW_TRIAL_2026-12-13.md) showed the score does not predict views.

Or from GitHub: Actions → **Gemini review** → release tag, asset name, title, kind, round. The report lands in the run summary and as an artifact.

`--kind`: `reel` (stoic reels, MOTICLIPS, THE RECALL), `short` (Shorts cut from a longer piece), `freq`, `realms`, `long` (horizontal YouTube). Kind changes the rubric (only reels and Shorts are judged on the loop) and the sampling rate (4 fps up to 90 s, 2 fps to 4 min, 1 fps beyond; Gemini's own default of 1 fps misses one-frame flashes).

Output: `reviews/<SLUG>/round-<N>.json` (file SHA-256, model, cost, every finding) and `round-<N>.md`. Commit both with the render's PR; they are small. Exit code 0 PASS, 1 needs work or round cap, 2 error.

**PASS** means all of: score ≥ 9.0, hook verdict "stops the scroll", no blocker or major finding, and every machine check (resolution, H.264, 10 Mbps+, -14 ±1 LUFS, true peak ≤ -1 dBTP) passing.

## The loop

1. **Machine gates first.** Fix what they fail before spending a Gemini round.
   Then look at the frames yourself: for every shot with a person or an animal, step through at 6 frames a second or more, at a size where you can count. Count ears, eyes, arms, hands, fingers, legs and tails at the start, the middle and the end of each head or body turn. 037 MAYBE went through six Gemini rounds with a three-eared stallion (Dec 2026).
2. **Round 1.** Run the review on the exact file that will be uploaded. Every round asks "What makes it a 9?" (DIRECTION.md rule 44). The script does it; in the Gemini app, type it. Below 9 with no answer, ask again before fixing. Work from the top of that list.
3. **Triage every finding** in the `round-N.md` triage table: *fixed* or *rejected*, with one line why. Reject when:
   - it conflicts with a hub rule (DIRECTION.md, CAPTIONS.md, LOOPING.md, TRANSITIONS.md, CAMERA.md win over Gemini);
   - it asks for a different concept, a brighter tone, dancing, emoji, promises or em dashes;
   - it is taste with no rule behind it and the owner's direction says otherwise;
   - Claude can check it against the file and it is not there (extract the frame at that timestamp with `ffmpeg -ss <t> -i <file> -frames:v 1` and look). Gemini can misplace a timestamp by a second or two; look either side before rejecting.
4. **Fix and re-render.** A finding that points at one stretch of 6 s or less (early reveal, glitching hand or face, popping prop, stall) is fixed with the `pickup-lane` skill, run by you, not handed to the owner: plan, make it on a free route, splice, check, then re-review the whole file. Regenerate a whole clip only when the shot itself is wrong or two pickups failed the join check, and say which in the triage. Paid generation (Runway, ElevenLabs) still needs the owner's yes; prefer code and free-lane fixes.
5. **Round 2, then 3**, each on the new file. The script feeds the last round's findings back so Gemini says which were fixed.
6. **Stop at PASS or after round 3.** At the cap, stop: hand the owner the render, its score, the open findings, the triage and what would make it a 9, and let them decide. Two models agreeing with each other can loop forever or sand off bold choices; `--force` is only for when the owner asks for another round.
7. **Lessons go into the hub.** A finding that recurs across renders becomes a rule in the right file (DIRECTION.md, CIRCUIT_QUALITY.md, hook-lab), the same way past lessons were hard-coded.

## When Gemini fails

Owner's rule, Dec 29, 2026: it usually works for him, so he runs it. This covers renders and plan reviews.

1. **Two tries, then stop.** A failure is an error message, an empty reply, or no answer after 5 minutes. Make the second try in a fresh chat, in a new tab, with one prompt under about 4,600 characters. A low score or a refusal is an answer, not a failure.
2. **Hand it to the owner the same day**, in one message:
   - the exact file to attach, by name, and where it is on his computer (send it in the chat too if it isn't there);
   - the finished prompt in a copy box, with "What makes it a 9?" already in it;
   - the profile to use: Roman Banks, Neon model (gemini.google.com/u/1/app);
   - what to send back: Gemini's whole answer, pasted into the same chat.
3. **Log it** in the run record: the failed tries, and "waiting on the owner's Gemini run". The piece stays unreviewed and private until the answer is in.
4. **When he pastes the answer**, save it as that round's report in `reviews/<SLUG>/`, marked "run by the owner", and carry on at step 3 of the loop (triage). It counts as a normal round; failed tries do not.

## Cost

About $0.10 to $0.30 per round for a 50 s reel at 4 fps (gemini-4-neon: $3 per 1M input tokens, $15 per 1M output and thinking tokens), more for long-form. Each report records the exact cost; put the total in the PR.

## Comparing two versions (DIRECTION.md rule 45)

Marks wander between chats: one unchanged file scored from 6.5 to 8.3 in an evening. So never say a new cut is better, or worse, from one side-by-side or from scores given in separate chats.

1. Copy both files to neutral names (`clip_1.mp4`, `clip_2.mp4`) and attach them to one message in a fresh chat with the standard wording: `npm run review:compare -- --prompt`.
2. The first line must confirm the sound and the frame rate. If it doesn't, discard the answer.
3. Swap the files and do it again in another fresh chat.
4. Add both runs to `reviews/order-test/log.json` and run `npm run review:compare`. It answers with the winner, or a tie.
5. For a choice that matters, do the same with ChatGPT Astra 6.3, which watches video too.

## What Gemini is not

- Not the judge of whether NDCH's niche will respond. Seven-day views, hook-lab's outlier scan and the owner's eye decide that.
- Not the first look at the concept. That happens before clips are made: rule 42, `docs/PLAN_REVIEW.md`, `npm run review:plan`.
- Not a replacement for the owner's final approval before anything is posted.
