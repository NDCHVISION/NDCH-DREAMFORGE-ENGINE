# Gemini review: WHERE IT LANDED (art film, artifact 024)

Gemini 4 Neon in the Gemini app, 2026-12-23, hub rubric. It saw 540p or 720p review copies with sound (browser uploads are capped at 3.8 MB) and was told not to judge compression. No API cost. Final file: `Where_It_Landed_NDCH_9x16.mp4`, sha256 `af388c1e004b`. Release gate: PASS.

| Round | Score | Hook | Verdict |
|---|---|---|---|
| 1 | 6.5 | weak | NEEDS WORK (bar 9.0) |
| 2 | 8.8 | stops the scroll | NEEDS WORK (bar 9.0) |
| 3 | 8.5 | stops the scroll | NEEDS WORK (bar 9.0) |

**Stands at 8.5, under the 9.0 bar.** Three rounds is the cap. The owner decides whether it goes out as is.

## Triage

| Round | Finding | Fixed / rejected | Why |
|---|---|---|---|
| 1 | 0:28.0 "Turn it over" ghost (blocker) | fixed | My splice missed frames 845-858; fixed |
| 1 | 0:00-2.5 slow push (major) | fixed | Faster opening move |
| 1 | Flat robotic voice (major) | fixed | Every line re-voiced with the setting that won a blind test |
| 1 | Captions over cuts / over the payoff (major) | fixed | Clear sooner where the 1.5 s gap rule allows |
| 1 | 0:29.5 camera speed snaps at the restart (major) | fixed | Same fix as the hook |
| 1 | Sand stiff mid flip (minor) | left | Left |
| 2 | Captions hold ~.5 s past some cuts (minor) | left | They follow the voice; kept |
| 2 | 0:17.5 particles snap into columns (minor) | left | Minor |
| 2 | 0:24.0 last line fades in over bright geometry (minor) | left | See the caption rule below |
| 2 | 0:25.0 half-second insert feels rushed (minor) | left | Minor |
| 3 | 0:27 sand turns into a stiff cone during the flip (major) | fixed | After round 3: sand now pours through the turn and fills the glass from the neck. Gemini has not seen this fix |
| 3 | 0:16.5, 0:24.0 captions over bright gold (minor) | left | Minor |
| 3 | 0:29.5 framing bump at the loop (minor) | rejected | Measured: seam step 3.2 against 2.9 around it |

**Caption rule.** Gemini wants captions gone as soon as the voice ends. Our release gate fails more than 1.5 s without one, so they stay up to that limit.

**Reading the score.** The same film moved by up to 1.7 points between rounds without getting worse, so take a single score as roughly plus or minus one. The findings are worth more than the number.
