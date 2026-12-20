# Pickup lane: fix one beat, keep the reel

DIRECTION.md rule 41. Owner asked 2026-12-20.

**Where it came from.** A chase.h.ai Instagram carousel (Dec 2026). The creator's 480p draft revealed a
monster's eye too early. Instead of rerolling the film, he took two frames (empty snow, then the open
eye), generated a 3 s pickup for 3 credits, and spliced it back with FFmpeg. His speed and cost
benchmarks were single, self-timed runs whose numbers disagreed between the caption and the slides, and
the repo is gated behind a comment-for-DM, so none of his code is used here. The method is what we took.

**Why it matters for NDCH.** A reel with one bad stretch was a full clip regeneration: 10 s at 12
credits a second on Runway, or a day of free-lane quota, and a new take that can break something else.
A pickup replaces only the stretch, from the cut's own frames, and leaves the voice, music, captions and
loop seam exactly where they were.

## When to use it

| Problem | Pickup? |
| --- | --- |
| A reveal lands early or late; a hand, face or prop glitches for a moment; a figure pops | Yes |
| A 1 to 6 s stretch reads soft, stalls (release gate `stall`) or breaks rule 5 for a beat | Yes |
| The whole shot is wrong (wrong light, wrong place, wrong person) | No: rebuild the clip |
| More than 6 s | No: it's a new shot (the script refuses it) |

## Steps

1. **Find the window.** Note where the broken stretch starts and ends in the finished cut (`--in`, `--out`,
   seconds). Gemini review findings and the cinetic rhythm map give timestamps.
2. **Plan it.** Nothing is spent here.

   ```sh
   npm run pickup -- plan renders/<reel>/<ID>_FINAL.mp4 --in 3.2 --out 4.6 --id 043_eye_early
   ```

   Writes `renders/pickups/<id>/` (git-ignored): `first.png` (the cut at in minus the blend),
   `last.png` (the cut at out plus the blend), and `plan.json` with the window, how many seconds to make,
   the routes with their cost, and a free-lane job to paste into `free-gen/request.json`. Default blend:
   4 frames at each join (`--blend 0` for a hard cut when the join already sits on a cut).
3. **Write the prompt.** Describe only what happens between the two frames, in the cut's own look,
   with rule 4 (name the light, give the move a shape). Keep camera and light the same as the cut.
4. **Make it, cheapest route first.**

   | Route | Cost | Pins the end frame |
   | --- | --- | --- |
   | `code`: re-render the window in the engine that made the shot (cpp-3d-styles, code-3d-inserts, Remotion, the anime engine) | Free | Yes |
   | `free-wan`: Wan 2.2 I2V on the free lane, from `first.png` | Free (ZeroGPU quota) | No |
   | `runway-gen45`: from `first.png` | 12 credits a second | No |
   | `runway-keyframes`: `promptImage` with `first.png` at `"first"` and `last.png` at `"last"`, on a model that accepts a last position (check the Runway API docs for the model) | Check before asking | Yes |

   Paid routes need the owner's yes, with the exact prompt shown first. Make two takes on the free lane.
5. **Splice and check.**

   ```sh
   npm run pickup -- splice renders/<reel>/<ID>_FINAL.mp4 <pickup.mp4> --plan renders/pickups/<id>/plan.json
   ```

   The pickup is scaled and centre-cropped to the cut's size and frame rate, laid over the window with a
   cross-blend at each join, and the cut's audio is copied untouched. Options: `--offset` (skip a
   settling first moment of the pickup), `--speed` (retime between 0.8 and 1.25; outside that,
   regenerate), `--preset slow` for the release encode (CRF 18 either way).

   The check fails, and exits 1, if the length changed by more than a frame, the audio packets differ,
   or a join is below SSIM 0.7. It writes `check.json` beside the result. A failed end join on a
   first-frame-only route usually means: pin `last.png` (code or keyframes), add blend frames, or move the
   window's end onto a cut.
6. **Watch the joins at full speed**, then run the whole reel through the release gate and
   `gemini-review` again (rules 36, 37). A pickup is new picture, so it is checked like any other.

## Notes

- The splice works on any finished file: reels, Shorts, MOTICLIPS, THE RECALL, FREQ and REALMS cuts.
- Grade: the pickup takes its look from `first.png`, so it usually matches. If it doesn't, grade the
  pickup to the cut before splicing rather than regrading the reel.
- Log each real use in the reel's lessons file: what broke, the route, the cost, and whether the joins
  held. The first real use is the trial: record it below.

## Trial log

| Date | Reel (posted no.) | Window | Route | Cost | Joins (start / end SSIM) | Verdict |
| --- | --- | --- | --- | --- | --- | --- |
| 2026-12-20 | Self-test on a synthetic cut (`pickup.test.ts`, plus a manual run) | 2.0 to 3.2 s | test clip | Free | 0.95 / 0.86; a mismatched pickup failed at 0.40 / 0.38 as it should | Tooling works; waiting for the first real broken beat |
