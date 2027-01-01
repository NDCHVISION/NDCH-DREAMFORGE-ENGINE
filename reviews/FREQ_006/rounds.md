# FREQ 006 · Gemini review

Gemini app, Roman Banks profile, Dec 31, 2026, hub rubric with "What makes it a 9?". It saw 576 px review copies with sound (browser uploads are capped at 3.8 MB) and was told not to judge compression. Neon was picked each time; the footer of rounds 1 and 2 read "Auto", so only round 3 is certainly Neon.

| Round | File | Score | What it said first |
| --- | --- | --- | --- |
| 1 | Short v1, 52 s, opens on 9 s of the kaleidoscope | 6.5 | Opening too abstract and long, static ending, loop does not close, captions |
| 2 | v2, 44 s, opens on the sprint, 4 s of kaleidoscope | 6.8 | Drop the pattern, break up the long runs, end on a stride |
| 3 | v3, 36 s, the whole day in two-second shots | 7.4 | Open on the dark street, no dissolve at the loop, clipped feet, stiff boxing stance |

The owner asked for the final files to go through Gemini on Dec 31, so there are two more Short rounds and two on the full film. Those ran as the NDCH account on Neon. The posted Short: sha256 `ba8a958636526088745860ffb6fe24ca8e4cecd2047a39591e40fca2f158ad35`. The posted full film: sha256 `e51814ad9abd1d2424eff15e7e9056c5c9e04b920f5623212042e36e6d08e894`.
| 4 | v6, calmer stair shots, no flashing | 7.5 | Hook stops the scroll. Seven night runs in a row, clipped foot, hard cut to the pattern |
| 5 | v7, two tighter night runs, melt into the pattern | 7.5 | Same night-run rhythm, pattern off tone, stiff arms after the line |

| Full film | Score | What it said first |
| --- | --- | --- |
| 1 | 8.2 | Captions over pale marble and gold, head cut off at 0:58, two still shots at 1:38 |
| 2, all of those fixed | 7.8 | Captions over pale marble and gold again, top line meets his head, still shots |

No blockers in any of the four. The full film scored lower after every note was fixed, and round 2 asked for the shade, push-ins and dissolves that are already in the file: read the notes, not the number (rule 45).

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

### Full film and Short rounds 4 and 5

| Finding | Decision |
| --- | --- |
| Head cut off on the front run, 0:58 | Fixed: real, replaced with a clean front run |
| Captions over marble and kaleidoscope | Fixed: a shade behind the captions on every pale shot, deeper in the kaleidoscope |
| Two 8-second still shots, 1:38 | Fixed: four framings that keep moving in, with the stadium he is looking at |
| Hard cuts in and out of the kaleidoscope | Fixed: short dissolves |
| Hands clipped at 0:06, feet on the stairs at 1:10, long stand at 2:50 | Fixed: reframed |
| Ending too abrupt | Rejected: the last fifth of a second measures -60 dB, already silent |
| Strides look frozen | Rejected: the stride completes twice a second; once-a-second sampling shows one pose |
| Take the kaleidoscope out | Rejected: it is the signature of the piece and the owner likes it |
| Top line NDCH · FREQ 006 meets his head and the lights | Open: hide it after the opening in FREQ 007 |
| Seven two-second night runs in the Short | Open: vary the cut lengths in FREQ 007 |

After the last round the owner had the sitting shot taken out ("he looks so sullen here"). Two standing shots already in the film replace it; nothing else changed. freq:qc and flash:check pass again. Gemini has not seen that swap.
