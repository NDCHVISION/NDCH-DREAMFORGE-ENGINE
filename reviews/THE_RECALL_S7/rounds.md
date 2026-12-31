# Gemini review: THE RECALL S7 MOTION (artifact 031)

Gemini 4 Neon in the Gemini app, 2026-12-28, hub rubric, a fresh chat per round. It saw 540p review copies with sound (browser uploads are capped at 3.8 MB) and was told not to judge compression. No API cost. Final file: `Who_Is_Still_Waiting_On_A_Promise_You_Made_NDCH_The_Recall_S7_9x16_v12.mp4`, sha256 `31a4abb57542`. Release gate and loop check: PASS.

| Round | Cut | Score | Hook | Verdict |
|---|---|---|---|---|
| 1 | v9 | 5.5 | soft on payoff | NEEDS WORK (bar 9.0) |
| 2 | v10 | 7.5 | stops the scroll | NEEDS WORK (bar 9.0) |
| 3 | v11 | 8.2 | stops the scroll | NEEDS WORK (bar 9.0) |
| 4 (Dec 30) | v12 | 8.2 | stops the scroll | NEEDS WORK (bar 9.0) |

**Stands at 8.2, under the 9.0 bar.** Three rounds is the cap; the owner asked for a fourth (Dec 30, 2026: "run it") and ran it himself in his Gemini. v13 (`..._9x16_v13.mp4`, sha256 `d8ed419ff368`) does everything on round 4's route to a 9, passes the release gate and the loop check, and has not been scored. Scores from separate chats are not a trend (rule 45).

## Route to a 9 (round 4, rule 44)

| Gemini's change | Points it gave | How | Done in v13 |
|---|---|---|---|
| 0:30 show him jumping on "Anansi jumped anyway" | 0.4 | it said a new shot | yes, in code from the plate: he loads, the branch bends, he launches on the word |
| 0:32 impact, splash and a four-frame punch as he reaches the crocodiles | 0.2 | code | yes, on the frame his feet hit the water (0:34) |
| Dark behind the header; opening line off until frame one | 0.2 | code | yes, a soft patch behind the letters only, so his face stays bright |

## Triage

| Round | Finding | Fixed / rejected | Why |
|---|---|---|---|
| 1 | 1:11 fades to black at the loop (blocker) | fixed | The close dissolves into the opening shot; last frame matches the first (SSIM 0.92) |
| 1 | 0:05 to 1:03 static shots, no pattern break (major) | rejected | The framing changed every 1.3 s in the file. Round 2 named the real fault: every change was the same punch-in |
| 1 | 0:59 "He jumped off and ran" but he never leaves (major) | fixed | Code pickup: he crouches, leaps to the bank and runs |
| 1 | Name cards over gold legs (major) | fixed | Own dark scrim, then moved off the figure |
| 1 | 0:05 dip to near-black (minor) | fixed | Push join |
| 1 | 0:32 repeats the hook shot (minor) | fixed | Opens on the fall, then the jaws |
| 1 | 1:03 flat into the moral (minor) | fixed | Deeper valley, swell back into the loop |
| 2 | Same punch-in and punch-out in every chapter (major) | fixed | A camera plan per scene (`moves` in reel_cfg.json) |
| 2 | 0:00 opening caption is an unfinished phrase (major) | fixed | The whole first sentence is there on frame one |
| 2 | No valley before the leap (major) | fixed | The den is quiet, one cut, bed 6 dB down |
| 2 | 0:44 and 0:14 legs cropped, card over the face (minor) | fixed | Wider framings, card below the feet |
| 2 | 1:11.8 closing line ghosts over the opening (major) | fixed | The line clears before the dissolve starts |
| 3 | 0:06 tree held 5.5 s (major) | fixed | It did cut once; now three angles: crane, crow and figs, wide |
| 3 | 0:42.5 soup held 6 s (major) | fixed | It did cut once; now three angles, the last on the hole |
| 3 | 0:16.5 caption over gold legs (minor) | fixed | Darker ground under every line |
| 3 | 0:56 six eyes instead of eight (minor) | fixed | Eight were there, but the zoom smeared a soft clip; the close shot is rebuilt from the sharp plate |
| 3 | 1:01 flat under "Two promises, broken" (major) | fixed | Bed drops 10 dB, sub hit on "broken" |
| 3 | 1:12 dissolve unfinished on the last frame (minor) | fixed | Done 0.13 s before the end |
| 4 | 0:30 "Anansi jumped anyway" and he sits still (major) | fixed | Code pickup, see the route above |
| 4 | 0:43 the big pour hides the hole (major) | fixed | The last line now shows the hole itself, close, from the sharp plate, soup running out of it |
| 4 | 0:32 no impact (minor) | fixed | Splash, sub hit, punch |
| 4 | 0:15 header lost over bright subjects (minor) | fixed | Soft dark patch behind it |
| 4 | 1:12 opening line ghosts into the loop (minor) | fixed | It stays off until frame one |

Found while fixing, not by Gemini: captions on IV and VII were set smaller because their lines were too long. Now three lines at full size.
