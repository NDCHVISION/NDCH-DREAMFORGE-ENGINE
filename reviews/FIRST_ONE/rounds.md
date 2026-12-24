# Gemini review: FIRST ONE (art film, artifact 019)

Gemini 4 Neon in the Gemini app, 2026-12-23, hub rubric. It saw 540p or 720p review copies with sound (browser uploads are capped at 3.8 MB) and was told not to judge compression. No API cost. Final file: `First_One_NDCH_9x16.mp4`, sha256 `f1489c99a93b`. Release gate: PASS.

| Round | Score | Hook | Verdict |
|---|---|---|---|
| 1 | 8.2 | stops the scroll | NEEDS WORK (bar 9.0) |
| 2 | 6.5 | weak | NEEDS WORK (bar 9.0) |
| 3 | 8.2 | stops the scroll | NEEDS WORK (bar 9.0) |

**Stands at 8.2, under the 9.0 bar.** Three rounds is the cap. The owner decides whether it goes out as is.

## Triage

| Round | Finding | Fixed / rejected | Why |
|---|---|---|---|
| 1 | 0:04.5 framing cut flips screen direction, flips back at 0:08.0 (minor) | fixed | The rest of the chain mirrored in round 3 so it always falls one way |
| 1 | 0:22.0 captions "It opened on a tap." stays about 2.5 s after the voice ends (minor) | fixed | Clears sooner |
| 1 | 0:29.5 loop ghosted cross-dissolve from the centred wide into frame 0 (major) | fixed | Hard cut into the opening shot instead of a dissolve |
| 2 | 0:00 first domino soft (major) | fixed | Deeper focus |
| 2 | 0:02 the first shot runs the other way (major) | fixed | Mirrored, with the closing shot so the loop still matches |
| 2 | 0:06.5 "jump cut" (major) | rejected | No cut there; rejected |
| 2 | 0:22-26 dead zone (major) | fixed | Last line 1.3 s earlier |
| 2 | Wording "It opened on a tap" (minor) | left | Kept, it names the frame one tap |
| 2 | Loop: 0:29.5 vs 0:00 (blocker) | left | It is a cut on the action into the opening shot; kept |
| 3 | 0:29.5 the chain is fallen at 0:29.0 and standing at 0:29.5 (major) | left | True: that cut IS the reset into the opening shot. Left; a dissolve would blur the hook |
| 3 | 0:29.5 first domino upright then tilted at 0:00 (major) | rejected | Measured: the seam step is 8.1 against 7.5 and 8.2 beside it |
| 3 | 0:06.5, 0:18.5 captions stay after the line (minor) | left | See the caption rule below |
| 3 | 0:29.8 no tap to lead into the loop (minor) | fixed | A tap now leads into the loop |

**Caption rule.** Gemini wants captions gone as soon as the voice ends. Our release gate fails more than 1.5 s without one, so they stay up to that limit.

**Reading the score.** The same film moved by up to 1.7 points between rounds without getting worse, so take a single score as roughly plus or minus one. The findings are worth more than the number.
