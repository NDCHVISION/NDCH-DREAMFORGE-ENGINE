# From clips to coverage (DIRECTION.md rule 44, on trial from 038)

Owner asked 2026-12-29: move "from single clips to coherent filmatography", with more consistency in that direction.

## Why our reels read as clips

Checked in the hub on 2026-12-29:

1. **The seed has five slots, and each slot is one picture.** `express-build.ts` fixes five segments, each with one `visual`. Every seed from 030 to 042 (engine numbers) has five.
2. **So one shot carries one whole idea for 5 to 10 seconds.** 031 held three shots for 10 to 12 s each. That is the "hold" fault Gemini keeps finding.
3. **Each clip is generated alone.** "One room, one master" (docs/EXPRESS.md) ties the look together, but nothing locks an object, a wall, a light direction or a hand from shot to shot. 031's shackle changed shape between two shots of the same box.
4. **Directing comes after the clips exist** (rule 43). It rescues footage; it can't ask for the angle that was never shot.

The re-cuts of 031, 032, 034 and 035 broke that habit by hand. This makes it the plan.

## What a film does instead

It shoots a **scene**: one place, one light, the same few things, seen from several distances, then cuts between them. The unit is the scene, not the clip.

| Today | Coverage |
| --- | --- |
| 5 prompts, 5 pictures | 1 or 2 scenes, 5 to 7 setups, 15 to 25 cuts |
| A new image for each line | We come back to an image, and it has changed |
| Transitions hide the join | A look, a hand, a sound or a light causes the cut |
| Continuity by prompt wording | Continuity by reusing the same plate |

## The scene sheet (write it before any still)

1. **Place.** One master plate. Where the light comes from. What is behind the camera.
2. **Locked things.** Each person, hand, prop: one approved picture each. Every shot reuses that picture; none is re-described in words.
3. **The thread.** One object or gesture that returns at least three times and is different each time (031: the palm holds a shackle, a key, raw iron, nothing).
4. **Setups.** Five to seven camera positions in that place:

   | Setup | Job |
   | --- | --- |
   | Wide | Where we are |
   | Subject | Who it is about |
   | Detail | Hands, tools, the thing itself |
   | Reaction | Her face after the event |
   | Reverse | What she sees |
   | Insert | The one impossible or macro image |

5. **Cut list on the words.** Each cut names its setup and what causes it: *look* (she looks, we see it), *action* (starts in one shot, ends in the next), *light* (the flare in one shot dies on her face in the next), *shape*, *sound*, or *word*.
6. **State.** What has changed since the last time we saw this setup. If nothing has, cut it.

## Continuity check, at every cut

Same wall? Same light side? Same prop, same shape? Same clothes? Does something from shot A (light, embers, sound, smoke) survive into shot B?
Ask Gemini directly: "Does this play as one film shot in one place? Name every cut where the place, light or person stops matching." On 031 that question found all of the last fixes.

## What it costs

031's re-cut: 21 shots from four existing clips and stills from one locked hand. 0 credits. A person's face and big motion still need generated clips; details, inserts, light and props can come from plates and code.
Spend generated video on two or three performances, and let the coverage come from plates.

## Limits

- Lip movement, walking and hands that close still need generated video, and hands are where it breaks most.
- A plate that only zooms looks like a slide. It needs its own motion: flexing fingers, travelling light, smoke, embers.
- Too many cuts is its own fault. Keep rule 35's valleys: at least one shot is allowed to breathe.

## Rolling it out

- [x] Proof on a finished reel: 031 SAME IRON, Gemini 5.5 to 8.5 (2026-12-29)
- [ ] 038: scene sheet written before stills, shown to Gemini at the concept stage (rule 42)
- [ ] 038: board stage shows the cut list, not five stills
- [ ] After 038: if it scores and holds better than 037, add `scene` to the seed, let a segment hold several shots, and have `express-build.ts` require it
- [ ] Next re-cut to test it on: 033 HEARTWOOD (its X post on Jan 14 still has the old file)
