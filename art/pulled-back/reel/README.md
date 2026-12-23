# MOTICLIPS 003 PULLED BACK: reel v3 (Dec 22, 2026)

- File: `It_Only_Looked_Like_Retreat_NDCH_Moticlips_003_9x16_v3.mp4`, 1080x1920, 30 fps, 20.6 s, H.264 about 13 Mbps, -13.4 LUFS, true peak -1.9 dBTP. (v1, 25.06 s, kept beside it.)
- Numbered 003: GOLD IN THE CRACKS goes out first as 002.
- Changes from v1: first line on frame one; PULL and HOLD shortened; HOLD's breath matted out (v1 left a pale smear on his beard); AIM cuts in to the disc on "Everything else is weather"; the flight uses the arrow lifted from 05 MARK, not a drawn one.
- Release gate: passes all but voice-gap (1.89 s, 12.90 to 14.79 s). Reason: that is the release, the flight and the strike; the string crack, hiss and stone impact carry it, and a line over it would step on the peak.
- Build: from a folder with `music/gravitas-field.mp3` (`suno-archive`) and `vo/` (`vo-pulled-back`): `audio.py`, loudnorm to `audio_final.wav`, `render.py out.mp4`. Carousel slides for 002 and 003: `carousel_slides.py <out dir>`.
- Slot: Sat Jan 2, 11:00 AM CT (YouTube Fri Jan 1); carousel Tue Jan 12.

Steps
- [x] 01 PULL v4, 02 HOLD v2, 03 AIM v3, 04 RELEASE cut v2, 05 MARK v1
- [x] VO, music edit, foley, master, render v3, release gate
- [x] Carousel slides with lines, post kits 016 and 017
- [ ] Gemini review (rule 36)
- [x] Cover (Dec 22)
- [ ] Owner approval
- [ ] Schedule

## v3: the bowstring

The owner caught it: in v2 the string ran behind his head and his hand held nothing. It was wrong in 01, 03 and the release clip made from 01. `strings.py` now runs the string in front of his face to his fingers, with the arrow nocked on it, in the picks and in the clip frames up to the release.

Lesson: in every shot with a hand on something (string, rope, handle, blade), follow the object with your eye from end to end and check that it reaches the hand, before motion is made from the still.
