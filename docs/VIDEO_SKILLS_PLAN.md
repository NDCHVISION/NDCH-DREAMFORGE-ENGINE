# Plan: using Remotion and Paint MV across NDCH

Draft for review, 2026-11-29. Stress-tested with ChatGPT the same day; the agreed changes are folded in below.

**Goal set by the user:** the cheapest route that still looks high quality, never cheap-looking, and makes the
content more engaging. Minimal credits, least money in, biggest return.

## Direction it serves

NDCH is a motivation and positive media brand: no supplements, no consulting, kept apart from the MD work.
Four streams: the NVS DreamForge reels (cinematic stoicism, close to their planned end at 030),
NDCH FREQ (affirmation songs over binaural beats, made as cheaply as possible), NDCH REALMS (an experimental
song series heading for a 13-song playlist) and the faceless Shorts channels (SIDEHUSTLE-ENGINE, US audience,
built to monetize).

## Principles

1. **Add, don't replace.** The ffmpeg pipelines stay the backbone. New tools make pieces those pipelines take in.
2. **Near-zero spend per video.** Render locally with Remotion and ffmpeg. No cloud render services and no paid
   generation credits unless a step truly needs them. The cost moves into Claude's time writing reusable
   templates once, not into each render.
3. **Engagement is the test of quality.** Every template is built to hold the first 2 seconds (motion on frame one,
   the line readable at a glance) and to loop cleanly. Polish that doesn't move retention isn't worth building.
4. **One pilot, judged against what exists, before any template.** Keep the new version only if it is better.
   Every piece must beat the one before it.
5. **House rules travel with the tools:** never full black, chosen transitions of 0.5 to 0.8 s, the caption law,
   clean-loop endings, the casting rule, no hearts or emoji glyphs, positive tone, binaural QC for FREQ audio.
6. **No cadence promises** in any public copy these tools produce.
7. **Share the machinery, not the look.** One Remotion engine (audio analysis, lyric timing, type, camera, textures,
   safe zones, exports, checks); each stream and each realm sets its own palette, environment, motion language,
   typography and emotional arc. Thirteen realms that look like one animation recoloured would be a slideshow factory.
8. **Count build time as cost.** Free rendering isn't free production. Keep the first infrastructure pass small,
   and only build a reusable piece when the time it saves across future videos pays it back.

## What it costs

- **Remotion: $0 for NDCH today.** Its free licence covers an individual or a for-profit company of up to 3 people,
  commercial use included, with all features. Paid plans apply only at 4+ people ($25 a seat a month for creators,
  or $0.01 a render with a $100 monthly minimum for automators). Remotion 5.0 says the licence will "slightly change",
  so re-check before upgrading. Source: remotion.dev licence and pricing pages, read 2026-11-29.
- **Remotion itself has no credits.** The "Remotion costs a lot of credits" reputation most likely comes from two other things:
  its optional cloud rendering on AWS (Lambda), which bills AWS usage, and AI tools that spend tokens writing the
  code. Rendering on our own machine avoids the first; writing templates once and reusing them keeps the second small.
- **Paint MV:** the skills and libraries are free; the risk is the unlicensed engine, not money.
- **ffmpeg:** free, already the backbone.

## By stream

### FREQ

Today a FREQ video is the cover with a slow push-in, burnt-in `.ass` affirmation captions and the binaural master.

- **Remotion: a "living cover".** Keep the black marble, gold, emblem and type as they are, and add restrained
  light, depth, a soft metallic glint and affirmations revealed on the phrase. It reads the track's `captions_short.ass`
  timings, so `freq:qc` still checks words against `lyrics.txt`. Render it silent; `freq-video` muxes the binaural master.
  Reuse the lyric and motion modules built for REALMS Genesis rather than writing new ones.
- **Test on FREQ 001 I LOVE MYSELF:** A, the current push-in; B, the living cover; C, an illustrated environment
  only if B wins and there is reason to go further. B is the expected value pick.
- **No separate watercolour engine.** A painted look comes from the same Remotion system (below), not a Paint MV build.
  No claims about what specific frequencies do to the mind in any copy.

### REALMS (first creative pilot)

- **One reusable Remotion template, rendered locally, tested on REALMS 004 Genesis.** Motion synced to the music,
  synced lyrics and our own painted look.
- **Painted look without a painting engine:** layered artwork, textured masks, pigment reveals, procedural particles,
  parallax, light changes and slow, intentional camera moves. No frame-by-frame cartoon animation, and no code
  or assets from the unlicensed engine.
- **Beat sync used sparingly:** accents on chosen hits and big changes on section changes. Constant pulsing reads
  as a generic visualizer. Genesis should feel like a world being born, not a painting reacting to music.
- **Each realm is a config:** palette, environment, motion language, typography and emotional arc, so later realms
  share the engine but not the look.
- **One scene system, three edits:** the full 16:9 video (the whole journey), a 9:16 vertical (reframed, with its own
  text placement and focal points, never a crop) and a Short that opens on the strongest moment.
- **Prove it small first:** a 20 to 30 second section of Genesis before rendering the whole song.
- **Status:** the template is built (`remotion/src/realms/`, see `remotion/README.md`). Each realm's palette, seed,
  accents, camera drift, caption type and the vertical's staging live in its `mv/realm.json`. The Genesis proof is the
  23 s final-chorus window in 9:16 and 16:9; the full video waits for the user's yes.

### DreamForge reels (NVS)

- The series is near its end and its look is cinematic, not storybook, so **no Paint MV here**.
- Finish at 030 in its own cinematic look. **No retrofit** of past reels.
- Remotion only if a piece already built for REALMS fits, such as a closing title or a series compilation. Lowest priority.

### Faceless Shorts channels (SIDEHUSTLE-ENGINE)

- **Biggest money upside, so its pilot moves up to second.** Use Remotion for graphics that carry information:
  numbers revealed, side-by-side comparisons, growth over time, simple diagrams. Not decoration over stock footage.
- **Insert, don't rebuild:** render Remotion clips and drop them into the existing pipeline as modules.
- **Pilot on whichever channel currently leads** (the cross-channel topic test is still deciding where content lands).
- **Monetization risk matters more than polish:** YouTube can refuse to monetize repetitive, mass-produced content.
  Each video needs its own research and a real point; better visuals on thin scripts won't fix that.
- Animation fixes packaging and retention, not a weak topic. Check which of those is the actual problem before building.

## Order

1. **Baseline and rights check.** Note current retention and production time per stream, and confirm commercial
   rights for the music, art, fonts and footage each pilot will use.
2. **Install Remotion** in `remotion/` (user's yes). Build the small shared core: title card, synced text, one
   audio-reactive element, horizontal and vertical layouts. Keep this pass small.
3. **REALMS 004 Genesis pilot:** a 20 to 30 second proof, then (if approved) the full video, the vertical and the Short.
4. **Shorts pilot:** one information-graphics Short on the leading channel, clips inserted into the existing pipeline.
5. **FREQ 001 living cover:** A/B against the current cut, reusing Genesis's lyric and motion modules.
6. **DreamForge:** finish at 030; reuse an existing module only if it clearly fits.
7. **Repeat what worked** across several comparable uploads before calling it a win.
8. **Scale the winners:** the rest of the REALMS playlist with its own configs, then FREQ and the Shorts channels.

Paint MV: no separate build and no licence request for now. Revisit only if the Remotion painted look falls short.

## How we judge

Per pilot, against the version it replaces:

- **Shorts:** YouTube's "stayed to watch" share, average percentage viewed and average view duration.
- **Full videos:** opening retention, average view duration and returning viewers.
- **Both:** shares, saves where shown, subscribers gained, the user's own eye, and the production time and cost per video.

One upload can't settle it; topic and timing swing results more than visuals at current view levels. Keep a change
only when it wins again on comparable uploads and the extra work is worth it. Decide on results, not on how much was made.

## Risks

- **Licence:** PDoomVideo has no licence, so none of its code or assets go into anything we publish.
- **Style drift:** a cute cartoon look doesn't fit NDCH. The painted look stays an option per realm, not a house style.
- **Build-time creep:** effects that look impressive but don't move retention get cut.
- **Audio:** any re-encode can collapse the binaural difference; `freq:qc` gates every FREQ render.
- **Cost creep:** cloud rendering or per-video AI generation would undo the cost goal. Neither is in this plan.
- **Upkeep:** a second toolchain (Node + Chrome) beside ffmpeg. Keep it in `remotion/`, separate from CI.

## Stress test, 2026-11-29

ChatGPT's critique agreed with Remotion rendered locally and the Genesis pilot, and changed the plan in five ways:
drop a separate watercolour engine, share code but not the look, count build time as cost, move the Shorts pilot up,
and judge on YouTube's own retention metrics across several uploads. All five are folded in above.
Not adopted: its channel view figures, effort percentages and numeric win thresholds, which were its own estimates
and not checked against current analytics.
