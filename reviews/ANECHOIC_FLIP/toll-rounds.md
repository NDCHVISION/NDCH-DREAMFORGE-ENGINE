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

**Gemini: no verdict.** It refused twice ("I'm having a hard time fulfilling your request"), once per file, with two wordings. Other reviews in the same account were refused that evening too. Under rule 36 the owner has the file and the prompt.

Final file: `ANECHOIC_toll_ndch.mp4`, SHA-256 `78e6f7901402001781784981f5284e26223620d4638fbe968e5e10a966fc120c`, 1080x1920 H.264 CRF 16, -14.0 LUFS, peak -4.0 dBFS, 0 flashes (rule 46). Not booked.
