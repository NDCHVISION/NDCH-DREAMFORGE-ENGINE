# NDCH camera and house style

Proposed 2026-11-30, binding from the next reel, posted 031 (engine `NDCH_037`), once merged. Earlier reels keep the plans
they were made with.

## Why

Most of our recent clips sit still. In 036 RECEPTION three of the five clips were
`Locked camera` or `Camera holds still`, so the frame only moved when the subject did.
A camera that moves with intent is the cheapest engagement we can buy: it costs no
extra credits, it gives frame one motion (the opening rule), and it hands the
transitions something to carry (TRANSITIONS.md, "follow the motion").

## One house style: Gilded Cinematic

Every NDCH reel from posted 031 (engine 037) on looks like one film series:

- **Look:** photoreal live action, never cartoon, toy, pixel or storybook.
- **World:** dark stone, black marble, bone plaster, monumental places. Never full black.
- **Light:** one motivated warm gold light source (#C6A94F) per shot: a high window,
  a doorway, low sun. Black #1A1A1A, bone #F5F2EB, gold; crimson #DC143C only as an accent.
- **Lens:** shallow depth of field, soft haze or dust in the light, fine film grain.
- **Cast:** the casting rule holds (diverse casting, with each person's complexion or heritage named in the prompt; see docs/EXPRESS.md).
- **Camera:** slow, deliberate, motivated moves, chosen per beat (below). This is the
  part that makes it a style rather than a palette.

### Why not the "10 animation styles" looks

The viral "Claude animation styles" reels (8-bit, chalk, toy bricks, soft 3D, Ghibli-like
and so on) are mostly not AI video. Claude writes the animation as code (HTML canvas,
SVG or Three.js, or React scenes rendered with Remotion), and a headless browser or
Remotion renders it to MP4 on your own machine, so they cost no generation credits.
That technique is worth having, and DreamForge already has it: `remotion/` for REALMS,
and the coded style engines in `.claude/skills/` (`anidoodle` with 32 styles, `animate`,
`huashu-art-motion`; see `.claude/skills/ANIMATION_SKILLS.md`). Those stay the tools for
REALMS and FREQ. For the reels the looks are too playful and read as "AI demo", which
works against Stoic films; VIDEO_SKILLS_PLAN.md already rules a cute cartoon look out.

So: the reels stay Gilded Cinematic. When a piece is coded in Remotion instead of
generated (a title card, a closing symbol, a FREQ or REALMS insert that sits beside a
reel), it draws in **gold line on near-black** with the same palette and the same
camera language, so it reads as the same brand. REALMS and FREQ keep their own
per-realm looks (VIDEO_SKILLS_PLAN.md, principle 7) but use the camera grammar below.

## The camera grammar, beat by beat

Pick the move from what the beat means, not from what looks dramatic. This is the
`cinematic_grammar_constraint` from 017 (compression, expansion, rotation, fracture,
stillness) turned into wording Runway follows.

| Beat | Feeling | Grammar | Move | Runway wording |
| --- | --- | --- | --- | --- |
| Hook | Something is already happening | compression | Push-in or close track on the action | "Slow dolly push-in, already moving on the first frame, toward ..." / "The camera tracks beside the hands as ..." |
| Build | Pressure gathering | compression | Steady push-in, or a low angle creeping closer | "Slow dolly push-in over 5 seconds toward ..." / "Low-angle camera pushes in slowly ..." |
| Pivot | The view changes | rotation | Arc around the subject, or a sideways track with foreground passing | "Slow arc left around ..., revealing ... behind them" / "The camera trucks right past a stone column in the foreground, revealing ..." |
| Realisation | Attention lands | stillness + focus | Rack focus from foreground to subject | "Rack focus from ... in the foreground to ... behind it. The camera stays still." |
| Resolution | Release, scale, calm | expansion | Pull-back or crane up revealing the space | "Slow crane up and pull back, revealing ..." / "The camera pulls back slowly as ..." |
| Rise / triumph | Standing taller | pedestal | Pedestal up past the subject | "The camera rises slowly from ... to ..." |
| Loop close | Back to the start | mirror | The hook's move, or the one held shot | Reverse of the hook move, or "Locked camera. The camera remains still." |

**At most one held shot per reel.** A locked camera is a statement (the physics is the
motion, the camera watches). Used once it lands; used three times the reel goes flat.
The hook is never held (opening rule).

### Moves to avoid

- **Dolly zoom, whip pan, crash zoom:** models warp the space and they read as tricks.
- **Pushing toward a closed door or hinged object:** in 036 the door opened or changed
  every time (EXPRESS.md, "Motion that survives Runway"). Track past it, or stop short.
- **Two moves in one clip** ("orbit while craning up"): pick one; if a beat needs two,
  it is two clips.

## How to write the camera into a prompt

Runway's own guidance (help center Gen-4 article; runway.com camera prompts and camera
control pages, read 2026-11-30): name one primary move, give it a direction and a
speed, say what the move reveals, and phrase everything positively.

Formula: **[camera move + direction + speed] → [subject action] → [what the move
reveals] → [what stays fixed] → [light and look].**

- **One primary move per clip.** Name it first.
- **Always a speed word,** often a duration: "slow", "steady", "over 5 seconds".
- **Say what comes into view** rather than stacking verbs: "revealing a doorway of gold light".
- **Positive phrasing.** "Smooth, stable camera" rather than "no shake"; "Locked camera.
  The camera remains still." rather than "no camera movement". Keep the few "stays shut"
  lines that 036 proved necessary, phrased positively where you can.
- **"Cinematic" moves nothing.** Name the move.
- **Bind the subject to the camera** with a verb: "the camera follows behind her at her pace".
- **Give the motion to things that can't break:** the camera, light, haze, fabric, water, dust.

## Joins follow the camera

The camera move sets the transition (TRANSITIONS.md):

- A push-in at the end of a clip → **push-dissolve** (`dissolve`).
- A crane up or pedestal → `slide_up`; a descent → `slide_down`.
- A truck right → `slide_right` (the story moves the way the camera moves).
- A rack focus → `blur`.
- The loop closes on a camera move, not an object move (EXPRESS.md).

## In Remotion (coded pieces)

For ready-made moves, borrow the camera-move cards in `video-shotcraft`
(`.claude/skills/video-shotcraft/`). The same grammar, as transforms: a push-in is a slow scale from 1.00 to about 1.08 with
ease-in-out; a truck is a translate with foreground layers moving faster than the
background (three depth layers is enough for parallax); a crane is a vertical translate
with the horizon line moving. Keep it slow. Constant drifting reads as a screensaver,
so a coded piece moves on the beat changes, like a camera operator would.

## Planning shots

`cinematic-director` (`.claude/skills/cinematic-director/`) plans Runway shots for the
reels. Its shot list takes each beat's move from the table above, and every prompt
still goes to the owner before anything is generated.

## Sample prompts (Gilded Cinematic, for review, nothing generated)

1. **Hook, compression.** Slow dolly push-in, already moving on the first frame, over 5
   seconds toward a brown-skinned man's hands as he pulls a worn leather strap tight
   around his wrist in a dark stone hall. A single shaft of warm gold light from a high
   window rims his knuckles; dust drifts through the beam. Smooth, stable camera. Black
   stone, bone highlights, gold light, shallow depth of field, fine film grain.
2. **Pivot, rotation.** Slow arc to the left around a woman with deep brown skin standing
   still at the centre of a vast black marble hall, the camera circling at an even pace.
   As it turns, a tall doorway of warm gold light comes into view behind her. She stays
   still, breathing, her gaze steady. The hall keeps its exact geometry. Gold rim light,
   deep shadow, faint haze.
3. **Resolution, expansion.** Slow crane up and pull back from a lone figure standing on
   wide stone steps at dawn, revealing the full scale of an ancient colonnade washed in
   warm gold light. The figure stays small and still at the centre. Smooth, stable camera
   movement, long soft shadows, morning haze, fine film grain.

## Enforced (from posted 031, engine 037; `lib/production-rules.ts`, rule 3)

`scripts/express-build.ts` refuses a seed whose clip visuals break these:

1. Every `segments.*.visual` names its camera (a move, or a lock for the one held shot).
2. At most one held shot (`locked`, `static`, `camera holds still` and the like) per reel.

What the builder can't check, review at phone size: the move actually happened in the
clip, it is one move, and the joins follow it.

## Finishing look (`clip_grade`)

Five clips from three sources (Runway, FLUX/Wan on the free lane, upscales) read as one
film only when they share a grade. Since 035 BACKWASH a seed can finish each clip in the
engine, before transitions and captions (`lib/clip-grade.ts`):

```json
"clip_grade": {
  "1": { "look": "ndch_gold", "grain": 0.6, "sharpen": 0.25, "vignette": true },
  "2": { "look": "ndch_gold", "echo": 1, "echo_top": 0.5, "grain": 0.7, "sharpen": 0.55, "vignette": true }
}
```

- `look: "ndch_gold"`: the house grade (deep blacks, no green in the shadows, gold highlights). Put it on every clip.
- `echo` 0-1: the psychedelic multiple exposure. Bright crests, spray and light double upward with red/blue fringes; dark areas stay clean. Image and video models would not draw this (035: Runway gen4 image, FLUX and Wan all ignored it), so it is made here, for free.
- `echo_top` 0.2-1: keeps the echo in the top part of the frame so a figure lower down stays solid (035: the waves multiply, the man does not).
- `grain`, `sharpen` (use about 0.55 on upscaled free-lane clips), `vignette`.
- `exposure` (-0.5 to 0.5) and `contrast` (0.7 to 1.3) trim the finished grade per clip: lift a shot that sits too dark for a phone screen, or tame a harsh, high-contrast Runway face (034 ANECHOIC: clip 2 exposure 0.3, clip 1 contrast 0.85).
