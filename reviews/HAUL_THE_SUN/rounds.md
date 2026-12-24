# Gemini review: HAUL THE SUN (art drawing, artifact 025)

Gemini 4 Neon in the Gemini app, 2026-12-23, hub rubric. It saw 540p or 720p review copies with sound (browser uploads are capped at 3.8 MB) and was told not to judge compression. No API cost. Final file: `Haul_The_Sun_NDCH_9x16.mp4`, sha256 `490abc00f88b`. Release gate: PASS.

| Round | Score | Hook | Verdict |
|---|---|---|---|
| 1 | 7.5 | stops the scroll | NEEDS WORK (bar 9.0) |
| 2 | **9.2** | stops the scroll | **PASS** |

## Triage

| Round | Finding | Fixed / rejected | Why |
|---|---|---|---|
| 1 | 0:26.5 last caption under the wipe (major) | fixed | Shorter take, clears before the wipe |
| 1 | Captions at 80% (major) | fixed | 77% |
| 1 | 0:02-4 stall after the hook (major) | fixed | Second line earlier |
| 1 | 0:19 long pause inside "Step. By step." (minor) | fixed | Tighter take |
| 1 | 0:05.5 caption lingers (minor) | fixed | Follows the voice |
| 1 | Loop tail quiet (minor) | left | Left (0.5 s) |
| 2 | 0:05.5 caption lingers after the voice (voice now ends 6.0) (minor) | left | See the caption rule below |
| 2 | 0:20 gold stays on the first "Step." (minor) | left | Minor |
| 2 | 0:27.5 wipe edge visible at the loop (minor) | left | Minor |

**Caption rule.** Gemini wants captions gone as soon as the voice ends. Our release gate fails more than 1.5 s without one, so they stay up to that limit.

**Reading the score.** The same film moved by up to 1.7 points between rounds without getting worse, so take a single score as roughly plus or minus one. The findings are worth more than the number.
