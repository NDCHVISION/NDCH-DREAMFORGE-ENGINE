# Gemini video review: MOTICLIPS 004 HUNGER WAITS

Gemini 4 Neon in the Gemini app, Dec 28, 2026 (chat gemini.google.com/app/dd06fe2e97eb21cf). It saw 720p review copies with sound. No API cost. Final file: `art/hunger-waits/reel/Hunger_Knows_How_to_Wait_NDCH_Moticlips_004_9x16_v2.mp4`, sha256 `1bb4967b228e`.

| Round | File | Overall | Hook | Story | Rhythm | Picture | Audio | Ending | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| 1 | v1 | 7.8 | 9.5 | 6.5 | 9.0 | 8.5 | 9.0 | 6.5 | FIX FIRST |
| 2 | v2 | 9.3 | 9.5 | 9.0 | 9.5 | 9.0 | 9.5 | 9.5 | SHIP, no findings |

## Triage, round 1

| Finding | Fixed / rejected | How |
|---|---|---|
| 10.0 to 11.5, major: the miss does not read | fixed | New slide 04b THE MISS at 11.5 to 12.9: the torn, empty hollow, two bounds of prints, a skid. On-screen "He missed." with no voice, music pulled down |
| 14.5 to 15.0, major: near-white end card is a flash | fixed | Dark navy card, bone title |
| 16.0 to 16.5, major: loop snaps | fixed | Title gone before the last 0.4 s, which dissolves into frame one |

## Machine checks, v2

1080x1920, 30 fps, H.264 20.5 Mbps, 17.5 s, -14.6 LUFS, true peak -1.6 dBTP. Release gate (report-only for this reel): hook-text, caption-copy and stall pass. Two checks do not pass:

- **voice-gap** (3.30 s at 3.85 to 7.15, 2.40 s at 9.35 to 11.75): kept on purpose. The silence is the wait the reel is about, with wind, a twig snap and a held breath under it.
- **hold** (8.42 s from 7.13): the detector misses the real cuts at 10.0, 11.5 and 12.9 between dark blue shots. Longest real hold is 3.0 s.

A score moves by about one point between rounds, so read 9.3 as "no open fault", not as a rank.
