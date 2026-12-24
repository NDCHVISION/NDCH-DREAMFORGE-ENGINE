# Gemini review: OUT OF STEP (art film, artifact 021)

Gemini 4 Neon in the Gemini app, 2026-12-23, hub rubric. It saw 540p or 720p review copies with sound (browser uploads are capped at 3.8 MB) and was told not to judge compression. No API cost. Final file: `Out_Of_Step_NDCH_9x16.mp4`, sha256 `606b55388e5a`. Release gate: PASS.

| Round | Score | Hook | Verdict |
|---|---|---|---|
| 1 | 8.2 | stops the scroll | NEEDS WORK (bar 9.0) |
| 2 | 8.2 | stops the scroll | NEEDS WORK (bar 9.0) |
| 3 | 8.5 | stops the scroll | NEEDS WORK (bar 9.0) |

**Stands at 8.5, under the 9.0 bar.** Three rounds is the cap. The owner decides whether it goes out as is.

## Triage

| Round | Finding | Fixed / rejected | Why |
|---|---|---|---|
| 1 | 0:00.0 voice enters late (~0.8 by its ear) (minor) | fixed | In round 3: the take opened with 0.7 s of murmur |
| 1 | 0:06.0 ~2 s gap before "Up close" (minor) | left | The rise before the close shot |
| 1 | 0:16.0 caption over bright gold + motion blur: scrim behind caption (major) | fixed | Dark pool behind the caption |
| 1 | 0:22.0 caption lingers (minor) | partly | The line now fills more of its caption; see the caption rule below |
| 1 | 0:29.5 music dips at the tail before the restart (minor) | fixed | The last sound rings on into frame one |
| 2 | 0:00 voice at 1.0 s (major) | fixed | Real, same murmur defect (0.7 s). Fixed |
| 2 | Cuts at 0:15.5 and 0:25.5 want a low hit (minor) | fixed | Low hits on both cuts (15.6 s, 25.7 s) |
| 2 | 0:16.5 caption over bright pendulums (minor) | left | Already on a dark pool |
| 2 | 0:22.5 caption lingers after the line (minor) | fixed | The line had 0.5 s of murmur in front; now fills its caption |
| 3 | 0:15.0 wants a hit into the close-up (major) | left | A low hit now sits on that cut (0:15.6), it did not register; kept subtle |
| 3 | 0:10.5, 0:22.0 captions stay after the line; 0:25.0 last line starts before the cut (minor) | left | See the caption rule below |

**Caption rule.** Gemini wants captions gone as soon as the voice ends. Our release gate fails more than 1.5 s without one, so they stay up to that limit.

**Reading the score.** The same film moved by up to 1.7 points between rounds without getting worse, so take a single score as roughly plus or minus one. The findings are worth more than the number.
