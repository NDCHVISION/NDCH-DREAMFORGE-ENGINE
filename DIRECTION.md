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
