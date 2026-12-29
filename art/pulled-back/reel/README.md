# MOTICLIPS 003 PULLED BACK: reel v7 (Dec 22, 2026)

- File: `It_Only_Looked_Like_Retreat_NDCH_Moticlips_003_9x16_v7.mp4`, 1080x1920, 30 fps, 20.6 s, H.264 about 12 Mbps, -14.2 LUFS, true peak -2.7 dBTP. (v1, 25.06 s, kept beside it.)
- Numbered 003: GOLD IN THE CRACKS goes out first as 002.
- Changes from v1: first line on frame one; PULL and HOLD shortened; HOLD's breath matted out (v1 left a pale smear on his beard); AIM cuts in to the disc on "Everything else is weather"; the flight uses the arrow lifted from 05 MARK, not a drawn one.
- Release gate: passes all but voice-gap (2.59 s, 12.20 to 14.79 s; the line now clears at the release). Reason: that is the release, the flight and the strike; the string crack, hiss and stone impact carry it, and a line over it would step on the peak.
- Build: from a folder with `music/gravitas-field.mp3` (`suno-archive`) and `vo/` (`vo-pulled-back`): `audio.py`, loudnorm to `audio_final.wav`, `render.py out.mp4`. Carousel slides for 002 and 003: `carousel_slides.py <out dir>`.
- Slot: Sat Jan 2, 11:00 AM CT (YouTube Thu Jan 7); carousel Tue Jan 12.

Steps
- [x] 01 PULL v6, 02 HOLD v3, 03 AIM v5, 04 RELEASE cut v2, 05 MARK v3
- [x] VO, music edit, foley, master, render v7, release gate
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

## v7: one arrow, made in Blender

The owner said the arrow still did not work. Asked about the arrow alone, with full-size frames, Gemini found the cause: every picture had been generated on its own, so there were three different arrows and his fingers held none of them.

- `arrow/arrow_blender.py` models one arrow (walnut shaft, gold bands, bone feathers, steel head) in Blender (`pip install bpy==5.3.1`, Python 3.13) and renders it at each shot's angle to `arrow/*.png`.
- Gemini cleared the painted arrow and string from each picture (`../pose/clean_*.png`).
- `arrow_fix.py` puts the arrow in: nocked between his first and second fingers, the string running through his grip to both tips, behind the bow in 01 and 04, on the mark in 03, buried in the stone in 05. At the release the whole arrow leaves, the string snaps straight on the recoiling bow and the hand opens.
- Gemini on the arrow alone: 3.5, then 6. After that the string was seated deeper in his grip in 02 and the release made faster and blurred (not scored again).

Lesson: an object that appears in more than one shot is modelled once and placed in each. Do not let each generated picture draw its own.

## v8: result-first opening (Dec 28, 2026)

Why: the Dec 28 trend check found MOTICLIPS 002 GOLD IN THE CRACKS at 6.0x the Instagram median, after THE ASCENT at 8.9x. Hook teardown (hook-lab section 4): both open on the event already happening (the mask mid-break, the climber mid-step under the stone). v7 opens on a held draw: the frames at 0, 0.5, 1 and 2 s are nearly the same and the strike waits until 14.5 s, so checks 2 and 4 are weak.

What: `render_v8.py` recuts v7's own frames and sound. Nothing new generated, no new wording.

```
REEL: MOTICLIPS 003 PULLED BACK v8
0.0s  the arrow strikes the gold disc, flash and burst; "It only looked like retreat." on screen
0.5s  burst settling, rain, the line held (VO starts at 0.25 s)
3.6s  cut to the archer drawing, "Let it pull you back." (v7 from frame one)
17.6s the flight lands on the strike again (0.45 s, no line), then the end card, which dissolves into frame one
CHECKS: 1 ✓ 2 ✓ (SSIM 0.22) 3 ✓ 4 ✓ 5 ✓ 6 ✓ 7 ✓ 8 ✓
```

- File: `It_Only_Looked_Like_Retreat_NDCH_Moticlips_003_9x16_v8.mp4`, 1080x1920, 30 fps, 21.0 s, H.264 CRF 16 (about 12.6 Mbps), -13.1 LUFS, true peak -1.4 dBTP.
- Release gate (`release_gate_v8.json`): all checks pass. The 2.59 s voice gap v7 waived is gone, because the last line now opens the reel.
- Wording: every line is v7's approved line; only the order changed, so no new Astra pass.
- Build: from this folder with v7's sound as `audio_v7.wav` (`ffmpeg -i ..._v7.mp4 -vn audio_v7.wav`), `python3 render_v8.py out.mp4`.

Steps
- [x] Teardown, recut, release gate (Dec 28)
- [ ] Gemini review (rule 36): this session can't create a release for the Actions review, and the Gemini app needs the owner
- [ ] Owner picks v7 or v8; if v8, swap the scheduled posts (Instagram, Facebook, X, TikTok Sat Jan 2; YouTube Thu Jan 7)
