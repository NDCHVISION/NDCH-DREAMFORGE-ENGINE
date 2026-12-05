# NDCH direction: decided before frame one

Owner asked 2026-12-03, binding from engine 038 (posted 032). 037 SAME IRON was drafted
before this rule and keeps its plan. Enforced in code: `lib/production-rules.ts` (rule 4),
checked by `scripts/express-build.ts`, tested in `direction-rules.test.ts`.

## Why

A one-line prompt leaves the model about a thousand choices to make, and it makes the
safest one each time: neutral mood, default colour, flat depth, one steady speed. That
is what makes AI video look cheap. Work that looks like a studio made it had those
choices made in advance, in four areas: movement, light, camera, sound.

- **Camera** is already law (CAMERA.md, rule 3).
- **Sound** is already law (sound direction schema, the opening-audio and mix rules).
- **Light** and **movement** were only house style. Rule 4 makes them law.

## Rule 4: every clip visual names its light and gives its movement a shape

**Light.** Name one motivated source or quality: a high window, low sun, the forge's
glow from below, rim light, a shaft of light through haze. Gilded Cinematic still sets
the palette (CAMERA.md); this rule makes each clip say where its light comes from.

**Movement.** Nothing moves at one steady speed. Each clip uses at least one of these
principles from Disney's *The Illusion of Life* (Thomas & Johnston, 1981):

| Principle | What to write in the visual |
|---|---|
| Ease in / ease out | "eases into the turn", "settles", "comes to rest", "gathers speed" |
| Anticipation (pull back, then act) | "draws back before she strikes", "coils", "leans back before he rises" |
| Follow-through / overlapping action (the body stops, the parts don't) | "the cloak settles a beat later", "sparks keep drifting after the hammer stops", "the chain keeps swinging" |

The build stops with a message naming the clip and what it's missing. It never
rewrites the prompt itself.

## Coded motion (Remotion: title cards, REALMS, FREQ inserts)

Linear motion is not allowed. Every `interpolate()` under `remotion/src` passes an
`easing` (use `theme.ease.*`), or carries a `// linear-ok: <reason>` comment on or just
above the call (e.g. a progress bar that has to move at a constant rate). Springs count
as eased. `direction-rules.test.ts` checks this on every CI run.

Source: the clipcat.app reel the owner shared 2026-12-03 ("If your Claude AI animation
looks cheap…"), checked against *The Illusion of Life*.

## Rule 5: presence (no dancing, no soft poses)

Owner asked 2026-12-05 after rejecting the first FREQ 004 render. Binding for every NDCH reel, FREQ and REALMS
from now on. Enforced in code: `presenceProblems` in `lib/production-rules.ts`, tested in `direction-rules.test.ts`,
which also runs it on the Shots section of every `freq/tracks/*/TREATMENT.md`.

The brand is grounded, strong and masculine. People on screen move with purpose: walking, running, training,
working, washing, climbing, standing their ground. Movement can be fast, constant and even psychedelic around them.
A figure standing still the whole time is not the answer either.

- **Never dancing.** No dancing, swaying, bouncing, grooving, shimmying, twirling or moving the body to the beat for
  its own sake. When a movement lands on the beat, it's because the work does (a footfall, a strike, a splash).
  The music drives the light, the world, the particles and the camera.
- **No soft poses:** hands on the head, hands on the chest or heart, hands on the hips, hugging or holding himself,
  arms flung wide, head thrown back, gazing up in rapture.
- **Faces:** a face shown has to hold up at full size. The procedural engine's heads don't, so engine-v2 keeps the
  hood rule; a lit face goes in only from photoreal footage.

The check flags those words in shot descriptions and prompts. It doesn't rewrite anything; it names the shot.
