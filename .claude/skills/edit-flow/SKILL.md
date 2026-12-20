---
name: edit-flow
description: >-
  The editing judgement that makes stitched shots play as one film: how motion, sound and pacing carry the viewer across every cut. Studied from the 22 editor tutorials @beegnyc used to teach an AI flow (Dec 19, 2026), adapted to NDCH. Use when planning `clip_transitions` and the sound plan for any reel, Short, MOTICLIPS, THE RECALL, FREQ or REALMS piece; when a render has good shots but no flow; and as the flow pass before gemini-review. Works with TRANSITIONS.md (the transition types) and rule 35 (peaks and valleys); it decides why and where, they decide which type.
license: MIT
metadata:
  origin: Hub-written (Dec 19, 2026). Curriculum and study prompt from @beegnyc's thread (x.com/beegnyc/status/2134363157141582132); the sources are listed in docs/edit-flow/SOURCES.md with per-source notes in docs/edit-flow/notes/. The rules are the hub's own reading of them.
---

# edit-flow

Every shot can look great and the film can still have no flow. Generated shots make this worse: each clip is born alone, at its own speed, with its own sound. This skill is the pass that joins them. It is about **what carries the viewer from one shot into the next**, and it runs before rendering (on the plan) and after (on the cut).

Sources and what each taught: `docs/edit-flow/SOURCES.md`, `docs/edit-flow/notes/`. Hub rules win where they differ (noted below).

## The pass: ask this at every cut

For each boundary, answer in the transition's `note` (the engine already requires one):

1. **What carries the eye?** Name one: direction of travel, a shape in the same spot, a gesture that finishes in the next shot, a light, a colour accent. If nothing, reorder the shots or make it a hard cut on a beat. (notes 04, 07, 20)
2. **What carries the ear?** Name one: a sound that spans the cut, a pulse under it, a riser into an impact, or a deliberate drop to silence. A cut with neither eye nor ear carry is the one that will feel off. (notes 12, 14, 16)
3. **What breaks if you remove it?** If nothing breaks, remove the transition and the shot it serves. (note 06, beegnyc's prompt)

## Motion and the eye

- **Movement hides the cut.** Keep direction of travel across the join; match small things too (head turned the same way, the same foot stepping, a shake down into a shake down). Flipping direction jars. (04)
- **Match speed across the cut.** Generated clips arrive at different speeds: retime so motion leaves A and enters B at the same pace. On a slide or move join, A accelerates into the cut (ease-in) and B decelerates out of it (ease-out), same direction. Save the one real slowdown for the line or the end card. (08)
- **Interpolate before you slow.** Run a clip through frame interpolation (free RIFE) before ramping it; slowing a raw 24 fps generated clip stutters. Ramp shape: snap in, slow hold, sharp out. Slow motion reads smoothest right after something choppier. (08)
- **Lock the shape.** For a match cut, the shared form (ring, emblem, eye, sun) sits on the same point of the frame in both shots; composite it there if generation drifted. Shoot or generate wider than needed so there's room to align. (07, 10)
- **Cut through a gesture.** Start a move in place A and finish it in place B; the motion carries the viewer across the change of place. (20)
- **Motivate the camera.** A move needs a cause in the frame: a sound turns a head, the camera follows. Push through something or pull out to reveal; no move for decoration. (06)
- **Before and after from one source.** Generate the after *from* the before still with framing locked, so the outline holds and it reads as one object changed. (10)
- **Bring an earlier shot back, wider.** The recognised image, reframed, now shows what it was part of. Pairs with the loop and the bookend rule in TRANSITIONS.md. (19)
- **One colour leads.** Mute the palette and lift one accent; where it sits in the frame is what the next shot picks up. (11)

## Sound across the cut

- **Audio first.** Lay voice and the chosen Suno take (with the binaural bed where it applies) before cutting picture. Mark drops and tempo shifts; put major transitions on them. This shows where a line runs long before credits are spent. (02, 15)
- **One unbroken sound over a move covered by several clips.** Footfalls, wind, breath, an engine: never retrigger at the cut. (16)
- **A steady pulse under uneven cuts.** Stitched generated clips force irregular lengths; a low continuous pulse keeps time so they feel deliberate. (14)
- **Drop the music where real sound can carry the beat.** One valley per reel where the track falls away and diegetic sound holds the rhythm, then the music returns. Silence is a sound. (13, 02)
- **Whoosh, riser, impact.** Whoosh for motion (heavy and slow for NDCH; light whips read comic), riser for tension, impact to land a change. Riser into impact for a reveal; music out, deep hit in on the new shot for the hardest scene change. (12)
- **Reverb on the tail only.** Keep the attack dry so the hit stays sharp; let only the end roll off. (15)
- **The solo test.** Before the mix, mute voice and music and play the effects alone. Cut any that fight the action (wrong weight, wrong direction, off the hit). (12)
- **Same key** when joining parts of different takes or tracks. (13)

## Pacing

- **Never one pace for long.** Shot length, shot motion and sound all set pace; vary them on the peak/valley map (rule 35). (02)
- **Steady, then break.** Run a few beats at an even rhythm so the viewer settles, then one hard change (a held silence, a cut to stillness, the end line) lands as the turn. (03)
- **Leave the pause that carries meaning.** Trim every gap, then put back the one where the line changes meaning or the feeling needs a beat. Emotion outranks smoothness. (04)
- **Land actions on beats** rather than cutting every clip on the beat; beat-cutting alone reads as a template. (02)
- **Compress repeated steps.** Several angles of one action, equal lengths, flowing in motion, makes a fast hook. (01)
- **Each shot sets up the next.** Let a shot raise the question the next one answers. (05)
- **Build, then hold.** Motion and sound build to the number, the line or the title; then hold it still, briefly (the reel still ends soon after the last line). (22)
- **Restraint.** If a big transition is on every cut, none lands. Too cutty is a failure. Watch it as a first-time viewer. (06, 18)

## Text and texture

- **Graphics on their own layer.** Captions, numbers, titles and end cards live in HyperFrames/Remotion over the footage, never baked into generated clips, so they can change without regenerating. (21)
- **Texture only where words still read.** Grain, lower frame rate and print texture hide the AI look on footage and stills; on text, keep it only if legibility holds. The caption law wins. (18, 10)
- **AI shots get more finishing, not less:** grain, slight chromatic aberration, 24 fps with motion blur, so they disappear into the rest. (18, 10)

## Where the sources conflict with the hub

- **Flash transitions:** TRANSITIONS.md bans white or flat-colour flashes. A flash is allowed only as a light-led bloom: a light already in shot A ramps up, never to flat white, the subject faintly visible through it, with a riser and a hit. That is the hub's flare-through done better. (09)
- **Comic timing and whip whooshes:** the mechanism stays (steady then break), the jokes don't. NDCH is grounded.
- **Product launch logic (05, 17):** NDCH sells no product. "Open on the chore and show the control that ends it" becomes: open on the weight the viewer carries, show the one move that ends it, one promise per reel.

## Steps

1. **Plan:** with the stills or shot list in hand, write each boundary's `note` to answer the pass (eye, ear, what breaks). Mark the music drop, the pulse sections and the one held moment on the peak/valley map.
2. **Cut:** retime for speed match, align shapes, lay the spanning sounds, run the solo effects test.
3. **Check:** `cinetic` (rhythm map, still passages, straight cuts) and then `gemini-review`. Ask Gemini directly: "Where does the flow break? At each cut, what pulls the viewer into the next shot, and which cut has nothing?"
4. **Deepen the curriculum (open):** 08 was watched by Gemini on 2026-12-19. Sources 20 to 22 are Notion recordings with downloads disabled and no transcript; their notes rest on beegnyc's one-liners unless the creator shares them. Run any source through a watching model (the Gemini app with Neon, or `gemini-review`'s raw mode) with beegnyc's study prompt from `docs/edit-flow/SOURCES.md`, and fold anything new into the notes and this file. The other sources were studied from transcripts and articles, so their visual detail can be deepened the same way.
5. **Carry lessons forward:** when a reel's flow fails or lands, add one line to the matching section here with the reel number.
