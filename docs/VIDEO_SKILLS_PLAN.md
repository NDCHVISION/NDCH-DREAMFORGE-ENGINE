# Plan: using Remotion and Paint MV across NDCH

Draft for review, 2026-11-29. To be stress-tested before anything is installed.

## Direction it serves

NDCH is a motivation and positive media brand: no supplements, no consulting, kept apart from the MD work.
Four streams: the NVS DreamForge reels (cinematic stoicism, close to their planned end at 030),
NDCH FREQ (affirmation songs over binaural beats, made as cheaply as possible), NDCH REALMS (an experimental
song series heading for a 13-song playlist) and the faceless Shorts channels (SIDEHUSTLE-ENGINE, US audience,
built to monetize).

## Principles

1. **Add, don't replace.** The ffmpeg pipelines stay the backbone. New tools make pieces those pipelines take in.
2. **Near-zero spend per video.** Both tools render locally with no generation credits. That suits FREQ and REALMS.
3. **One pilot, judged against what exists, before any template.** Keep the new version only if it is better.
   Every piece must beat the one before it.
4. **House rules travel with the tools:** never full black, chosen transitions of 0.5 to 0.8 s, the caption law,
   clean-loop endings, the casting rule, no hearts or emoji glyphs, positive tone, binaural QC for FREQ audio.
5. **No cadence promises** in any public copy these tools produce.

## By stream

### FREQ (best fit, first)

Today a FREQ video is the cover with a slow push-in, burnt-in `.ass` affirmation captions and the binaural master.

- **Remotion, pilot 1: a FREQ lyric layer.** A vertical composition that reads a track's `captions_short.ass`
  timings and animates each affirmation (words staggered in, the gold word given a soft glow, the cover breathing
  behind). The `.ass` stays the source of truth, so `freq:qc` still checks words against `lyrics.txt`.
  Render it silent; `freq-video` muxes the binaural master. Pilot on one 59 s short and compare it with the current cut.
- **Paint MV, later: one full FREQ music video**, the "full music videos for FREQ" idea. Horizontal for YouTube.
  FREQ 001 I LOVE MYSELF suits the cheerful watercolour look best. Only after the licence question is settled.

### REALMS

- **Remotion: one reusable "realm card"** (title, realm line, slow visualizer) driven by props, so the 13 playlist
  uploads share a look without hand work per song.
- **Paint MV: optional showcase** for the single strongest realm song, under the same licence condition.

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
3. REALMS card template.
4. Settle PDoomVideo's licence (ask its author, or replace the engine). Then one Paint MV pilot.
5. Port the winning Remotion templates to SIDEHUSTLE-ENGINE.

## How we judge

Per pilot, against the version it would replace: early swipe-away in the first 2 seconds, average view duration,
saves and shares, and the user's own eye. Decide on results, not on how much was made.

## Risks

- **Licence:** PDoomVideo has no licence. Monetized FREQ or REALMS videos made with it would be a real risk.
- **Style drift:** Paint MV's cute cartoon look could clash with the stoic NDCH reels. Keep it to FREQ and REALMS.
- **Audio:** any re-encode can collapse the binaural difference; `freq:qc` gates every FREQ render.
- **Horizontal only:** Paint MV renders 1920x1080. Vertical needs centre staging and a crop, or an engine change.
- **Upkeep:** a second toolchain (Node + Chrome) beside ffmpeg. Keep it in `remotion/`, separate from CI.
