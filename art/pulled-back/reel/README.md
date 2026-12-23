# MOTICLIPS 003 PULLED BACK: reel v6 (Dec 22, 2026)

- File: `It_Only_Looked_Like_Retreat_NDCH_Moticlips_003_9x16_v6.mp4`, 1080x1920, 30 fps, 20.6 s, H.264 about 13 Mbps, -14.2 LUFS, true peak -2.7 dBTP. (v1, 25.06 s, kept beside it.)
- Numbered 003: GOLD IN THE CRACKS goes out first as 002.
- Changes from v1: first line on frame one; PULL and HOLD shortened; HOLD's breath matted out (v1 left a pale smear on his beard); AIM cuts in to the disc on "Everything else is weather"; the flight uses the arrow lifted from 05 MARK, not a drawn one.
- Release gate: passes all but voice-gap (2.59 s, 12.20 to 14.79 s; the line now clears at the release). Reason: that is the release, the flight and the strike; the string crack, hiss and stone impact carry it, and a line over it would step on the peak.
- Build: from a folder with `music/gravitas-field.mp3` (`suno-archive`) and `vo/` (`vo-pulled-back`): `audio.py`, loudnorm to `audio_final.wav`, `render.py out.mp4`. Carousel slides for 002 and 003: `carousel_slides.py <out dir>`.
- Slot: Sat Jan 2, 11:00 AM CT (YouTube Thu Jan 7); carousel Tue Jan 12.

Steps
- [x] 01 PULL v5, 02 HOLD v2, 03 AIM v3 (turned), 04 RELEASE cut v2, 05 MARK v1
- [x] VO, music edit, foley, master, render v6, release gate
- [x] Carousel slides with lines, post kits 016 and 017
- [x] Gemini review (rule 36), three rounds Dec 22: 5.5, 6.5, 6.0
- [x] Cover (Dec 22)
- [ ] Owner approval
- [ ] Schedule

## v3: the bowstring

The owner caught it: in v2 the string ran behind his head and his hand held nothing. It was wrong in 01, 03 and the release clip made from 01. `strings.py` now runs the string in front of his face to his fingers, with the arrow nocked on it, in the picks and in the clip frames up to the release.

Lesson: in every shot with a hand on something (string, rope, handle, blade), follow the object with your eye from end to end and check that it reaches the hand, before motion is made from the still.

## v4 to v6: Gemini's review

The owner said the pose still looked wrong in v3 and sent it to Gemini. Its verdict: the fist was empty and low while the arrow sat at his mouth; remake the draw, do not patch it.

Fixed
- 01 PULL and 04 RELEASE: Gemini redrew the draw (`../pose/01_draw_gemini.png`): hand at his jaw, string and arrow meeting at his fingers. It lines up with 01 v3 to under a pixel, so `draw_fix.py` takes only his head, hand, the string and the arrow from it. Bone feathers, as in the other shots.
- 03 AIM, the flight and 05 MARK are turned, so he aims and the arrow travels left to right in every shot. (In 03 this puts the bow in his other hand.)
- The release is closer and half speed: the hand opens at his jaw instead of dropping. The line clears as the arrow leaves.
- The string snap and the stone strike were level with the music; the beat now steps back for both. Tension creaks under HOLD and AIM. The opening hit, reversed, leads back into the loop.
- The end card stays dark to the last frame.

Not taken: Gemini missed the bowstring in 02 and 03 (it is there; it was watching a small copy), and the slower middle and the repeated wide shot are taste or need new motion.
