# Gemini review trial, 2026-12-13

Owner's question: is a Gemini 4 Neon review worth adding to the pipeline (DIRECTION.md rule 36)?
Method: 5 posted NDCH reels, picked by all-time YouTube views (2 best, 2 weakest, plus 031 SAME IRON),
reviewed blind (views not shown) in the Gemini app (Google AI Pro, Neon model) against the rule 36
rubric, one reel per message, in one chat.

## Result

| Reel | YouTube views (all-time, Dec 13) | Gemini score | Hook verdict | Predicted swipe-away |
|---|---|---|---|---|
| 023 AXIOM | 151 | 5/10 | fails | 0:00-0:03, 7.5 s static opener |
| 020 SECOND MOVE | 138 | 5/10 | weak | 0:03-0:05, static after the opening line |
| 031 SAME IRON | 51 | 7/10 | stops the scroll | 0:08-0:18, 8-12 s holds, 5 shots in 51 s |
| 021 FAITH | 8 | 6/10 | weak | 0:00-0:02, dark blurred frames, hook text at 0:02 |
| 025 PARALLAX | 4 | 4/10 | fails | 0:02-0:03, static 6 s opener, hook text at 0:01 |

## What it means

1. **The score does not predict views.** The two most-viewed reels scored 5. View counts this small are
   noisy and depend on distribution and timing, so neither number should drive decisions alone.
   Do not gate releases on the score.
2. **The findings are consistent and checkable.** Every reel was flagged for the same faults:
   - openings that hold still for 3-7 s;
   - the hook line arriving 1-2 s late instead of on frame one;
   - voice gaps (dead air) of 2-5 s mid-reel;
   - single compositions held 7-12 s;
   - caption position drifting into the Shorts UI zone (reels before 035);
   - endings that fade to black instead of looping.
3. **The newer rules show up in the scores.** 031 SAME IRON (made under the 034 opening rule) is the
   only reel Gemini said stops the scroll. What it still flagged (long holds, voice gaps, artifacts) is
   what no rule checks by machine yet.

## Already covered by hub rules (no new rule needed)
- Caption size, position and contrast: caption law (CAPTIONS.md, `lib/caption-law.ts`), from 035.
- Camera named in every clip prompt, at most one locked shot: rule 3 (`lib/production-rules.ts`), from 037.
- Opening calmer than the reel fails: `scripts/motion_profile.py` (rule 35). Dead spots are listed, not failed.
- Music on frame one: `lib/opening-audio-check.ts`.

## Gaps found (no machine check yet)
1. Hook text on screen from frame one.
2. Longest single composition (hold) length.
3. Voice gaps longer than planned holds.
4. No single release gate whose PASS a post kit must carry, so checks are run by memory.

## Practical notes
- The Gemini app sometimes refuses a `youtube.com/shorts/...` link; the same video as
  `youtube.com/watch?v=<id>` worked.
- Manual reviews in the Gemini app cost nothing beyond the AI Pro plan. The API key for the automated
  workflow is not needed until manual reviews prove they change what gets posted. Decision on keeping
  AI Pro: before it renews at $19.99/mo (around 2027-02-13).
