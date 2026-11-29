# Plan: using Remotion and Paint MV across NDCH

Draft for review, 2026-11-29. To be stress-tested before anything is installed.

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

### FREQ (best fit, first)

Today a FREQ video is the cover with a slow push-in, burnt-in `.ass` affirmation captions and the binaural master.

- **Remotion, pilot 1: a FREQ lyric layer.** A vertical composition that reads a track's `captions_short.ass`
  timings and animates each affirmation (words staggered in, the gold word given a soft glow, the cover breathing
  behind). The `.ass` stays the source of truth, so `freq:qc` still checks words against `lyrics.txt`.
  Render it silent; `freq-video` muxes the binaural master. Pilot on one 59 s short and compare it with the current cut.
- **Painted look, later: one full FREQ music video**, the "full music videos for FREQ" idea. Horizontal for YouTube,
  FREQ 001 I LOVE MYSELF first. Likely path: build our own watercolour look into DreamForge, using Paint MV's skills
  as the method but not the unlicensed engine (check the licences of any open libraries we use). The alternative is
  asking the PDoomVideo author for a licence. Not built yet; the user picks the path.

### REALMS

- **Built: the REALMS music-video template** (`remotion/src/realms/`, see `remotion/README.md`). A full 16:9 video
  and a 9:16 Short from one composition, in our own painted dawn look (SVG, no Paint MV code, no images needed),
  beat-synced, with word-timed lyrics, a tailored transition at every section change and a clean loop. Per song:
  the audio, the lyric timing (offline aligner) and a small `realm.json`. Rendered locally for $0.
  Tested on 004 GENESIS. It replaces the DreamForge clip pipeline for REALMS uploads unless a song earns a showcase.
- **Next:** try it on a second realm with a different palette, then judge both against the old uploads.
  Optional image plates (one or two stills a song) only after the user approves the exact prompts.

### DreamForge reels (NVS)

- The series is near its end and its look is cinematic, not storybook, so **no Paint MV here**.
- Remotion only where it clearly beats what exists: possibly the end-title card (now ffmpeg `drawtext`),
  or a series-closer piece and the reel-to-FREQ pairing graphics once 030 is out. Low priority.

### Faceless Shorts channels (SIDEHUSTLE-ENGINE)

- Remotion suits data-led Shorts: animated numbers, comparisons, countdowns, and props-driven covers that
  automation can render in bulk. **Phase 3**, after DreamForge proves the workspace, and only after checking how
  that repo renders today. Templates would be ported, not rebuilt.

## Order

1. Install Remotion in `remotion/` (user's yes), render `NdchTitleCard`, look at the frames.
2. FREQ lyric-layer pilot on one track; A/B against the current cut; keep the better one.
3. REALMS template: built and tested on 004 GENESIS; next, a second realm and the A/B.
4. Pick the Paint MV path (our own watercolour look, or the author's licence). Then one painted pilot.
5. Port the winning Remotion templates to SIDEHUSTLE-ENGINE.

## How we judge

Per pilot, against the version it would replace: early swipe-away in the first 2 seconds, average view duration,
saves and shares, and the user's own eye. Decide on results, not on how much was made.

## Risks

- **Licence:** PDoomVideo has no licence. Monetized FREQ or REALMS videos made with it would be a real risk.
- **Style drift:** Paint MV's cute cartoon look could clash with the stoic NDCH reels. Keep it to FREQ and REALMS.
- **Audio:** any re-encode can collapse the binaural difference; `freq:qc` gates every FREQ render.
- **Horizontal only:** Paint MV renders 1920x1080. Vertical needs centre staging and a crop, or an engine change.
- **Cost creep:** cloud rendering or per-video AI generation would undo the cost goal. Neither is in this plan.
- **Upkeep:** a second toolchain (Node + Chrome) beside ffmpeg. Keep it in `remotion/`, separate from CI.
