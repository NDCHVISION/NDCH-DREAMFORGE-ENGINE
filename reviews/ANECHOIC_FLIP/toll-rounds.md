# ANECHOIC toll (TikTok video): review rounds

## Round 1, Dec 31, 2026: not approved

Same file to both. **Gemini 4 Neon 5.5. Astra 6.3 Medium 8.2.** They agreed on the top faults.

| Finding | Triage |
| --- | --- |
| Blocker (Gemini), major (Astra): at 3.3 s the bell jumps from full swing to centre in the same framing and reads as a broken render | **Fixed.** The cut goes to a tighter shot, about 15% larger |
| Major (both): the bell sounds synthesized | **Fixed.** Real CC0 recordings, one take per toll (`art/anechoic-flip/audio/`) |
| Blocker (Astra): sound carries on about 400 ms after the cut | **Fixed.** Zero from 3.300 s. Gemini asked for a soft thud there; rejected, since round 1 had one and it read as a fault |
| Major (both): sparks sit outside the lip, and the clapper contact is unclear | **Fixed.** The ball touches the lip, and sparks start at that point, fewer and dimmer |
| Major (Gemini): chain moves like a rod | **Fixed.** It bows behind the swing |
| Major (Gemini): the hold is frozen and looks stalled | **Fixed.** Slow 4.5% push |
| Major (Astra): identical swings | **Fixed.** Each swing loses 5% |
| Minor: rim near the frame edge, text near the caption zone | **Fixed.** Bell 4% smaller, text up 46 px |

## Round 2, Dec 31, 2026

**Astra 6.3 Medium: 8.8, APPROVED**, no blocker or major. It measured the audio but could not listen to it. Two minors for a 9, both applied after the review:

- sparks crossed the words: they now fade out above them
- faint room tone in the hold: removed

**Gemini on the work account: no verdict.** It refused twice ("I'm having a hard time fulfilling your request"), once per file, with two wordings. Other reviews in the same account were refused that evening too. Under rule 36 the owner has the file and the prompt.

File: `ANECHOIC_toll_ndch.mp4`, SHA-256 `78e6f7901402001781784981f5284e26223620d4638fbe968e5e10a966fc120c`, 1080x1920 H.264 CRF 16, -14.0 LUFS, peak -4.0 dBFS, 0 flashes (rule 46). Not booked.

## Round 3, Dec 31, 2026

**Gemini 4 Neon, run by the owner on the round 2 file (with Astra's two notes applied): 7.8, NOT APPROVED.** No blockers.

| Finding | Triage |
| --- | --- |
| Major: sparks are stiff spikes, with none visible on the third toll | **Fixed.** They arc, cool from white to red and fall, on all three tolls (84, 64, 54) |
| Major: the hold looks frozen and runs too long | **Fixed.** 6.2 s instead of 7.0 s, and the push goes from 4.5% to 7.5% |
| Minor: dead zero after the cut reads as a dropout | **Fixed.** Dark room tone at about -47 dBFS and an 18 ms fade. Astra wanted absolute zero; Gemini heard the file and Astra could not, so Gemini wins here |
| Minor: line 2 fades in softly | **Fixed.** Hard cut at 4.0 s |
| Minor: the tolls sound alike | **Fixed.** Three recordings already; now also 1 to 2% apart in pitch, with a different hand bell and anvil balance |
| Minor: bell lingers on the third apex | **Rejected.** All three swings have the same timing in code |

Version 4: SHA-256 `c462076f0d3d3f3f0faf3720a94056c65a2b156969135dbe1d55c675f83bf6e6`, 6.2 s, -14.0 LUFS, peak -3.9 dBFS, 0 flashes. Verdict in round 4.

## Round 4, Dec 31, 2026

**Gemini 4 Neon, run by the owner on version 4: 8.5, APPROVED.** No blocker or major. Hook, sound, motion, text, cut and hold all came back clean.

| Finding | Triage |
| --- | --- |
| Minor: the second toll's sparks form a tighter, more even burst than the other two | **Kept.** The approved file goes out as it is |
| Minor: the loop is a hard reset, masked by the first toll | **Kept.** The jolt out of the quiet is the point |

Its route to a 9: loosen the second burst, and add a 2 to 3 frame swell or chain creak just before the loop.
