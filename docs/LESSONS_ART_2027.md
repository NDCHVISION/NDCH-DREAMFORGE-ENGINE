# Lessons from the 2027 art run (ten coded films, three stills)

Written Dec 28, 2026. Source and rebuild notes: `art/ART_2027.md`. Every first version was shown to a reviewer who knew nothing about it, before anyone defended it.

## Story

1. **The new thing must do its job on screen.** BACKSTOP fitted a new catch that never caught anything; CLEARANCE, THE TAKE and OVERBURDEN explained in a caption what the picture never showed. If the caption is the only proof, stage the proof.
2. **Show the change of hands in one frame.** Two people in one shot, one stops, the other carries on. Cutting between close-ups of each reads as two unrelated people.
3. **People who leave at a cut leave the story.** Keep the same crew, the broken part and the removed parts in the next wide shot.
4. **A hold needs one thing moving in it.** A photo held for eight seconds dies; the same photo with a shadow arriving over six seconds is the best shot in the film.
5. **Close the loop with the situation, not only the shape.** The last frame should be the first frame's situation starting again.

## Physics that reviewers catch every time

6. Anything resting on a sheet that moves must move with that sheet. Never let it sink through.
7. A planted boot stays where it was put. Give ankles in world space and let the body follow; never blend two standing poses.
8. Nothing exits through a wall. Give it wheels, a rope and a door.
9. Wheels, hubs and spokes must touch. An emblem used as a wheel needs a plate at its hub.
10. Two plates in one plane flicker black. Offset one.
11. Check what is behind and in front of the mark along the whole path, not at one frame.
12. No sit, stand or turn in one frame. Pose changes need 30 to 45 frames and a foot path.

## Added after the second round of blind reviews

- **Hair is strands, not a cap.** `Actor.coils` in `cast.py` grows coiled hair from the scalp and thins it at the hairline. The sculpted cap was the first thing every reviewer called fake.
- **Show the cause before the effect.** THE LAST ROW showed the upside-down view ten seconds before it showed her upside down. Reviewers read it as a glitch. Swapping the two shots fixed it.
- **A hand at rest is a pose too.** Check it for fingers inside the thigh (SECOND HAND) and for a wrist bent the wrong way (THE TAKE: the resting bow is now searched for so the hand follows the forearm).
- **Never splice new frames onto old ones inside a shot whose length changed.** The camera runs on shot time, so the join jumps (THE NEGATIVE, frame 600).
- **Do not position a child object by `children[-1]`.** Blender sorts by name. That line moved the bow stick 2 cm off the bow. Address the object itself.
- **If a close-up's job is to prove skill and the model cannot carry it, cut the close-up.**

## Added after the Gemini round (Neon, Dec 28, 2026)

- **A bag needs a strap that goes somewhere.** NIGHT SHIFT's tool bag had a handle standing up in the air. Reviewers called it floating, and it was. Anything carried gets a visible load path to the body.
- **Look under the wheel.** SECOND HAND's standing foot went straight through the spinning flywheel in every shot. Three reviews missed it because it blurred. Check feet against moving parts with the blur off.
- **Water that is touched must move.** A still bowl reads as grey paint.
- **Two open pages with the same words is a mistake people catch.** Print each page once.
- **Let the wrist follow the forearm.** A hand nailed to a bow bends the wrist past anything a person can do. Swing it about the thumb.
- **Look for the wipe you already have.** CLEARANCE ended on the same bell position it opened on. Matching the camera turned a hard cut into the point of the film.
- **Light the clothes.** HIGH WATER's coat hid in the dark, and so did a trouser waistband poking through it.
- **Check a reviewer's claim against the frames before you act.** About a third of the notes were wrong. It called a recorded violin "MIDI" three times, and said a hand went through a shelf it passes above. Use it to find where to look, not as the verdict.

## Added Dec 30: asking for a 9 after the film is finished

- **Run every A/B in both orders, with the standard wording.** Asked loosely, Gemini changed its winner when the files were swapped. Asked to state the sound and the frame rate first, it gave the same answer both ways round, and so did Astra (DIRECTION.md rule 45).
- **A single mark is worth plus or minus one point.** Put old and new side by side before claiming a gain.
- **"What would make this a 9" gives good notes and a hopeful number.** It promised THE MARGIN 8.6 to 8.8; the fixes won it about a point against the old cut, and it is still near 7.5 to 8. Ask it of the plan, before anything is built.
- **Measure feet, don't argue about them.** Print how far each planted foot moves per frame. It showed no slide where the reviewer saw one, and showed a crossing far too fast that nobody had named.
- **Hide what is not in the scene yet.** A stack of loose sheets sat at the origin under the first page for five versions.
- **For a match loop, copy the lights and the props too,** not only the camera. Same framing with other light still flickers.

## Finish

13. Captions stay 358 px above the bottom edge (`finish2027.py` now refuses otherwise) and off faces.
14. Mix to a ceiling of 0.72 before AAC; encoding added more than 1 dB of peak.
15. Night scenes: judge them at phone size. The first NIGHT SHIFT was unreadable.
16. Captions are a separate pass over the clean picture, so a wording change never costs a render.
17. Send low-resolution frames (one every 12) for a blind look before the full render. It would have saved a full second render of nearly every film.

## Known limits, still true

Hair is still the sculpted cap in OVERBURDEN (seen from behind), BACKSTOP (under a hard hat) and the drawn films. Skin is smooth. Fingertips can miss a string by up to 5 mm, and the violinists' thumbs sit about 20 mm off the neck.
