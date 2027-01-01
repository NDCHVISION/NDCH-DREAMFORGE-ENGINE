# Pickup lane: fix one beat, keep the reel

DIRECTION.md rule 41. Owner asked 2026-12-20.

**Where it came from.** A chase.h.ai Instagram carousel (Dec 2026). The creator's 480p draft revealed a
monster's eye too early. Instead of rerolling the film, he took two frames (empty snow, then the open
eye), generated a 3 s pickup for 3 credits, and spliced it back with FFmpeg. His speed and cost
benchmarks were single, self-timed runs whose numbers disagreed between the caption and the slides, and
the repo is gated behind a comment-for-DM, so none of his code is used here. The method is what we took.

**Who runs it.** The agent working the render, not the owner: see "For agents" below.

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

## For agents (Claude, Claude Duet, Codex, Astra, Dot)

The owner does not run this lane: the agent working the render does. If you are fixing, reviewing or
finishing a render, this is your job, with no go-ahead needed for the free routes.

**Run a pickup on your own when:**

- a Gemini, Astra or fresh-eyes finding names one stretch of 6 s or less (a timestamp or a range);
- the release gate fails `stall` or `hold` inside one stretch of 6 s or less (rule 37);
- the owner says a moment is off ("the eye opens too early", "his hand glitches at 12 s");
- you are about to regenerate a whole clip for a fault that sits in a short stretch of it.

**Don't** run one when the shot itself is wrong (light, place, person, concept), the stretch is over 6 s,
or the fault is in the audio or the captions (fix those in their own files and re-render).

**Run it in this order, without stopping to ask:**

1. Pin the window: extract frames either side of the finding (`ffmpeg -ss <t> -i <file> -frames:v 1`)
   and set `--in` and `--out` on the frames where the fault starts and ends.
2. `npm run pickup -- plan <file> --in <s> --out <s> --id <posted no.>_<what>`.
3. Make it on the first route that fits: `code` for a code-made shot, else `free-wan` (two takes).
4. `npm run pickup -- splice ...`. On FAIL: try the other take, a different `--offset`, or more blend
   frames. After two failed pickups, stop and say so in the report.
5. Re-run the release gate and the Gemini review on the whole new file (rules 36, 37).
6. Add a row to the trial log below and commit it with the render's PR.

**Ask the owner only** before a paid route (`runway-gen45`, `runway-keyframes`): show the exact prompt,
the seconds and the credits from `plan.json`, then wait.

**Tell the owner after, in one line** (in the PR and the chat), with the reel's posted number:

> Pickup on 037 MAYBE, 12.4 to 13.6 s (hand glitch): free-wan, 0 credits, joins 0.91 / 0.84, gate and
> Gemini re-run PASS.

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
| 2026-12-22 | 037 MAYBE | 14.7 to 18.0 s (horses) and 18.0 to 23.3 s (fall) | code: unused parts of the original takes, re-cropped, slowed, upscaled | Free | Both windows start on a hard cut; the second ends inside the rebuilt dissolve | Sound copied bit for bit; release gate PASS; no arm or anatomy finding from Gemini |
| 2026-12-22 | RESONANCE: Hold Your Note (art film, no number) | 25.2 to 27.9 s (emblem held 4.87 s) | code: new Blender close-up, whole film rebuilt from its frames | Free | Hard cuts by design at 25.67 and 27.40 s, so SSIM not scored; checked by eye | Sound copied bit for bit; gate hold PASS (3.97 s); voice-gap still open for the owner; Gemini not run |
| 2026-12-22 | 034 ANECHOIC | 5 to 15.7 s (his hair and trousers), 41 to 45.5 s (ghost title), punch-ins 0 to 36 s | code, on the finished frames | Free | Hard cuts on the words, so SSIM not scored; checked by eye | Voice re-timed to the captions in v3; stall now PASS; hold and voice-gap still reported |
| 2026-12-22 | 035 BACKWASH | 14 to 25 s (murky wave, frozen from 23.6 s), 1.4 to 5 s (drip), 5 to 14 s (object on pier) | code: unused saved takes, graded and slowed with optical flow | Free | 0.5 s dissolves at both ends; checked by eye | Voice re-timed to the captions in v3, -13.9 LUFS; stall PASS; hold and voice-gap still reported |
| 2026-12-22 | 037 MAYBE (render 18) | 11.4 to 18.3 s (stallion named off screen, Gemini r17 major) | code: clip02 shots re-ordered (wide, horses, farmer), farmer shot slowed 3.5% | Free | Hard cuts on "stallion" and "The farmer said:", so SSIM not scored; checked by eye | Render 18 failed the hold check (wide and horses read as one 6.29 s composition); stallion timing fixed |
| 2026-12-22 | 037 MAYBE (render 19) | 8.1 to 14.4 s (one composition held 6.29 s, render 18 gate) | code: clip02 re-cut wide, farmer, horses, farmer, wide; punch-in tried first and failed | Free | Gate's own composition measure: longest 3.42 s | Release gate and Gemini re-run after render 19 |
| 2026-12-23 | 037 MAYBE (render 20) | 0:01.2 to 0:02.5 (horse melts into the gate, Gemini r19 blocker) | code: 5x whip with motion blend, road after it at 0.83x | Free | Stills: morph not readable; gate composition measure 3.13 s max | Render 20 gate PASS; Gemini 8/10, finding cleared |
| 2026-12-23 | 037 MAYBE (render 20) | 0:23 (muddy dissolve into the march) | seed: dissolve to hard cut | Free | Same reel length (blends borrow both sides) | Render 20 gate PASS; Gemini 8/10, finding cleared |
| 2026-12-23 | 037 MAYBE (render 20) | 0:37 to 0:41 (seated pair static) | code: eased push-in 1.00 to 1.10, back to 1.00 before the loop frame | Free | Stills | Render 20 gate PASS; Gemini 8/10, did not register the push-in |
| 2026-12-24 | 037 MAYBE (render 21) | 0:02 to 0:07.5 (one road shot over two lines, Gemini r20) | code: hard punch-in to 1.25 on "The farmer said:" at 0:05.2 | Free | Gate composition measure on clip 1: 2.21 s max | Render 21 gate PASS; Gemini 7.8/7.6, did not register the punch-in |
| 2026-12-24 | 037 MAYBE (render 21) | 0:37 to 0:41 (push-in not registered, Gemini r20) | code: push-in raised to 1.15 | Free | Stills | Render 21 gate PASS; push-in visible on frames |
| 2026-12-25 | 037 MAYBE (render 22) | 0:23 to 0:26 (the war march arrives before "But war came", Gemini r21) | seed: boundary 23 to 26 s, shot 3 slowed via clip_source_seconds, shot 4 re-cut from its own footage | Free | Composition measure 2.2 s and 3.17 s max; express-build compiles | Render 22 gate PASS; a 0.33 s flash at 28.6 s found on frames, fixed in render 23 |
| 2026-12-25 | 037 MAYBE (render 23) | 0:28.6 (0.33 s flash of the seated pair) | code: shot 4 piece starts after the source cut (7.42 s) | Free | Composition measure 3.5 s max; stills | Release gate and Gemini re-run after render 23 |
| 2026-12-23 | 034 ANECHOIC (v4) | 17.1 to 19.0 s (phone-lit face), 30.4 to 32.2 s (eyes), 38.5 to 43.8 s (walk and title) | code: unused stretches of clip01 re-lit; clean frames slowed with optical flow | Free | Hard cuts on the words; checked by eye | Gemini 6.8 to 7.5 after the first pass; loop PASS |
| 2026-12-23 | 035 BACKWASH (v4) | 13 to 25 s (synthetic water spout), 34.9 to 35.9 s (wave on "home"), 41.9 to 45.6 s (ending) | code: saved takes played back and forward, clip05 re-graded | Free | 0.5 s dissolves around the sea; checked by eye | Gemini 6.0 to 6.8 after the first pass; loop PASS |
| 2026-12-23 | WHERE IT LANDED (art 024) | 26.1 to 29.2 s (loose sand popped into a solid cone mid-turn, Gemini r3 major) | code: sand pours through the turn and fills from the neck; 92 frames re-rendered | Free | Same shots and cameras, frame for frame | Release gate PASS; seen by eye, three Gemini rounds already used |
| 2026-12-23 | FIRST ONE (art 019) | 0 to 2.1 s (soft, and falling the other way) and 23.1 to 30 s (last line late) | code: shot mirrored, deeper focus, line 1.3 s earlier | Free | Hard cuts at both ends; loop seam measured | Release gate PASS; Gemini 6.5 to 8.2 |
| 2026-12-23 | DEAD ENDS (art 027) | 20.6 to 24 s (left the mark, then came back) | code: the shot now walks round the whole mark | Free | Hard cuts at both ends | Release gate PASS; Gemini 5.5 to 8.3 |
| 2026-12-23 | KEEL (art 022) | 8.7 to 18 s in two stretches (nothing visibly caused the capsize or the righting, owner's note) | code: wave breaks on the mast, keel rocks and a swell tips it; whole drawing re-rendered | Free | Loop seam measured | Release gate PASS; blind check: both causes clear |
| 2026-12-27 | 037 MAYBE (version 24) | 0:19.7 to 0:22.3 (stallion grows a third ear) | code: ear traced and replaced by a fitted sky, 65 frames | Free | Same frames either side, no join | Sound copied untouched; release gate PASS |
| 2026-12-27 | THE RECALL S7 (v6 to v7) | slide IV, 24.9 to 32.0 s (the pluck is warped, owner's note: take 1 stretched the feather into a ribbon); slide I crows smeared by the slow-down | free lane take 2 for IV at real speed with a 3.4 s hold on the grip; I re-processed at 1.3x with real frames; 2 Blender re-renders | Free | Whole Blender shots swapped at slide cuts | Pluck clean, crows sharp; 0 luminance jumps |
| 2026-12-27 | THE RECALL S7 (v7 to v8) | slide IV, about 28 to 31 s (took his feather but the feather is not carried away, owner's note) | code: loose feather erased against a clean plate, same feather drawn hanging from the beak at 7 hand-marked positions, hidden behind the bright wing; Blender re-render | Free | Whole Blender shot swapped at the slide cut | Crow carries the feather out of frame |
| 2026-12-28 | THE RECALL S7 (v9 to v12) | slide IX, 56.1 to 63.9 s ("He jumped off and ran" but he never leaves, Gemini r1 major; soft eyes in the close ride, r3) | code: rider cut from the plate, crouch, arc and run on the words, then the crocodile alone; the close ride re-rendered from the sharp plate | Free | Hard cuts on the beat | Eight eyes and eight legs on the sampled frames; release gate PASS; Gemini 5.5 to 8.2 on the rounds before the last fixes |
| 2026-12-30 | THE RECALL S7 (v12 to v13) | slide IV, 28.8 to 32.0 s ("Anansi jumped anyway" and he sits still, Gemini r4 major); slide V, his feet meet the river; slide VII, 47 to 49.6 s (the pour hides the hole) | code: spider cut from the plate, crouch, branch bend, launch and fall with trailing legs; particle splash; the hole re-shot from the plate with a running stream | Free | Existing cuts and push join | Eight eyes and eight legs on the sampled frames; release gate and loop check PASS; not scored by Gemini yet |
| 2026-12-31 | THE RECALL S7 (v13 to v14) | slide VII, first 4.6 s (the open pour gave the trick away, Astra r5 major); slide IX, about 1.1 s after the leap (no landing or run, Astra r5 major) | code: drinking at the rim, leak and hole painted out of the plate, eye narrowing by a local warp; spider sprite sprinting on a close crop of the bank with drawn reeds and kicked earth | Free | Hard cuts inside the slide | Release gate and loop check PASS; first build failed the hold check (4.47 s), fixed with a cut to the crocodile; Astra r6 lists both as strengths |
| 2026-12-31 | THE RECALL S7 (v14 to v15) | slide III, 20.3 to 24.9 s (nobody is refused the figs, Astra r6); slide V, 32.0 to 36.6 s (the fall loses its momentum, both reviewers); slide VIII, 52.9 to 56.1 s (the oath has no gesture, Astra r6); "broken" at 62.7 s (owner) | code: crow, legs and falling spider cut from the plates with GrabCut inside hand-drawn skeletons, jointed legs, a rigid body with trailing legs, a water line that hides what is under it; the phrase re-read with the cloned voice and spliced in the silence before it | Free | Hard cuts inside the slides | Release gate and loop check PASS; first build failed hold (4.10 s) and stall (53 to 55 s), fixed with two new angles |
