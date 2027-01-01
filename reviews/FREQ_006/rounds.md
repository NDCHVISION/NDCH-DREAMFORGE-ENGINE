# FREQ 006 · Gemini review

Gemini app, Roman Banks profile, Dec 31, 2026, hub rubric with "What makes it a 9?". It saw 576 px review copies with sound (browser uploads are capped at 3.8 MB) and was told not to judge compression. Neon was picked each time; the footer of rounds 1 and 2 read "Auto", so only round 3 is certainly Neon.

| Round | File | Score | What it said first |
| --- | --- | --- | --- |
| 1 | Short v1, 52 s, opens on 9 s of the kaleidoscope | 6.5 | Opening too abstract and long, static ending, loop does not close, captions |
| 2 | v2, 44 s, opens on the sprint, 4 s of kaleidoscope | 6.8 | Drop the pattern, break up the long runs, end on a stride |
| 3 | v3, 36 s, the whole day in two-second shots | 7.4 | Open on the dark street, no dissolve at the loop, clipped feet, stiff boxing stance |

Round cap reached (3). The final file carries the round 3 fixes and has not been scored: sha256 `498f0135d12333bdca00ae6aa59c3dda5c022c8d903a2bf28a6fa176845ff76a`.

## Triage

| Finding | Decision |
| --- | --- |
| R1 captions FINISH / START do not match the vocal | Rejected: those tags are sung there (isolated vocal, TIMING.md). Rounds 2 and 3, told this, agreed |
| R2 captions are cut into fragments | Rejected: words build as they are sung; single sampled frames show part of a line |
| R1, R2 kaleidoscope too long at the front | Fixed: one second, as the turn from training to rest |
| R1, R2 long static ending | Fixed: ends on the walk after the finish line, 165.1 s in the song |
| R2 runs held 4 s | Fixed: street, track, stairs, boxing, sprint, two seconds each or less |
| R3 weak opening pose | Fixed: opens running at the camera in the dark street |
| R3 ghosting dissolve at the loop | Fixed: hard cut on the bar, the finish leads into the next dark morning |
| R3 feet clipped in the front jog and boxing | Fixed: full-body side run instead; boxing is one second, waist up |
| R3 floating back foot on the stairs | Fixed: that shot is gone (see below) |
| R3 daylight side sprint held 3 s, leg clipped | Fixed: replaced |
| R3 night side sprint clips the trailing foot | Left: one two-second shot, needs a new render |

Found by us, not Gemini: the tail of the line before the cut showed on frame one. `edit_final.py` now drops it.

Found by `flash:check` after the rounds, and missed by all three: the side view of the stairs flashed 4.5 times a second in the Short and the cut3m (limit 3). Both were recut. All four files now pass: full 2.5, Short 1.5, cut3m 1.5, hook 1.5.
