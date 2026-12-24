# Gemini review: CUT TO FIT (art film, artifact 020)

Gemini 4 Neon in the Gemini app, 2026-12-23, hub rubric. It saw 540p or 720p review copies with sound (browser uploads are capped at 3.8 MB) and was told not to judge compression. No API cost. Final file: `Cut_To_Fit_NDCH_9x16.mp4`, sha256 `9e92fc27f6b5`. Release gate: PASS.

| Round | Score | Hook | Verdict |
|---|---|---|---|
| 1 | 8.0 | stops the scroll | NEEDS WORK (bar 9.0) |
| 2 | **9.0** | stops the scroll | **PASS** |

## Triage

| Round | Finding | Fixed / rejected | Why |
|---|---|---|---|
| 1 | 0:00-2.0 caption over sparks (minor) | fixed | Dark pool behind the caption |
| 1 | 0:16.5 static pins hold 1 s (minor) | left | One second of rest before the turn |
| 1 | 0:18.5 caption lingers (minor) | partly | See the caption rule below |
| 1 | 0:26.5 final caption lingers (minor) | fixed | CAPEND 847 |
| 1 | 0:29.5 muddy crossfade + sound: grind should swell in before the restart (major) | fixed | Grind swells in before the restart |
| 2 | 0:02.0 camera drifts up as the sparks leave (minor) | left | Minor |
| 2 | 0:09.5 caption fade-in a touch slow (minor) | left | Minor |
| 2 | 0:25.5 last caption fades in over a bright floor (minor) | left | See the caption rule below |

**Caption rule.** Gemini wants captions gone as soon as the voice ends. Our release gate fails more than 1.5 s without one, so they stay up to that limit.

**Reading the score.** The same film moved by up to 1.7 points between rounds without getting worse, so take a single score as roughly plus or minus one. The findings are worth more than the number.
