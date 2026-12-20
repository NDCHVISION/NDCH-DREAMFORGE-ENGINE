# Paint MV in DreamForge: English summary and NDCH rules

The upstream docs are in Chinese. This file is the English working summary plus the rules DreamForge adds.
Read it first; the upstream `SKILL.md` files stay the reference for detail.

## What it does

A song plus timed lyrics becomes a watercolour-and-ink music video. Every frame is a pure function of song time,
painted with p5 + p5.brush in headless Chrome (Puppeteer), then encoded with the song by ffmpeg.

The look is fixed by the engine: storybook watercolour with ink lines, paper texture, "boiling" lines,
karaoke captions, brush-wipe transitions, a camera that always moves. Content (concept, characters, sets) is
designed fresh from each song's lyrics. Upstream says a user's own direction overrides its content defaults.

## The seven steps (from `paint-mv/SKILL.md`)

1. **Project:** `node .claude/skills/paint-mv/scripts/new_project.mjs <dir> --audio=<song> --lyrics=<srt|lrc> --title="..."`
   copies the engine, measures the beat grid, converts lyrics to `src/lyrics.js`, writes `src/song.js`, runs `npm ci`.
2. **Timing check:** contact sheet, and a short clip with sound if the beat or lyrics are flagged.
3. **Storyboard:** `paint-mv-storyboard` writes `STORYBOARD.md` (concept with a bookend twist, cast, one set per chapter, a shot per line).
4. **Characters and shared sets:** `src/characters.js`, `src/sets.js`, and a model sheet the user approves.
5. **Paint:** one subagent per chapter in parallel (`paint-mv-animate`), each checking its own contact sheets.
6. **Assemble:** check every chapter join, karaoke overlap, slow frames.
7. **Render:** `node render.mjs --frames=0:<dur> --workers=4`, then `--encode`, then frame checks (`paint-mv-render`).

## What it installs or runs (each needs the user's yes first)

- `fetch_upstream.mjs`: `git clone` of PDoomVideo (no licence, see `SOURCE.md`), then `patch`.
- `new_project.mjs`: runs `fetch_upstream.mjs`, then `npm ci` for p5 ^2.3.3, p5.brush ^2.2.3, puppeteer-core ^25.11.0.
- Needs Node 18+, ffmpeg, Google Chrome, git and patch on the machine.
- `align_lyrics.py` (only for untimed lyrics): `uv` installs faster-whisper and downloads a 0.5 to 3 GB model.
  **Skip it for FREQ:** each FREQ track already has timed `.ass` captions; convert those to SRT instead.

## NDCH rules

- **Use only on an explicit ask** for a painted / watercolour MV, most likely a FREQ or REALMS song.
  Never for the stoic reels; their look is cinematic, not storybook.
- **Licence first.** Don't publish or monetize a render from this engine until the PDoomVideo licence is settled.
- **Where projects live:** `renders/mv/<track-id>/` (git-ignored, because the project copies the unlicensed engine).
  When done, copy NDCH's own work (`STORYBOARD.md`, `src/ch/*.js`, `src/characters.js`, `src/sets.js`, `src/song.js`)
  into `freq/tracks/<track-id>/mv/` so it is kept.
- **Audio is the binaural master.** Feed `<track>_binaural.wav`. The final encode is AAC, so check the result
  with `npm run freq:qc` (or the same stereo-difference check) before calling it done.
- **Casting:** diverse (owner, 2026-12-09): any heritage, majority-group people included, varied across pieces. Upstream's "cute cartoon" cast still applies;
  NDCH characters can be people, animals or symbols, but no unintended racial juxtapositions.
- **Tone:** positive and affirming, matching the song. No hearts anywhere; no emoji glyphs; no calls to action.
- **Karaoke must meet the caption law:** cream body text `#F5F2EB` at 4.5:1 or better, gold highlight `#E9C46A` at 3:1,
  never over a face or the key action.
- **Never full black, transitions 0.5 to 0.8 s, and the end fades for a clean loop** (`TRANSITIONS.md`, `LOOPING.md`).
- **Vertical:** the engine is hard-wired to 1920x1080 at 24 fps (`core.js`, `studio.html`, the Chrome window size).
  For Reels and Shorts, either stage key action inside the centre 9:16 band and crop with ffmpeg, or change the
  engine size first and re-check every chapter. Re-time to 30 fps only if a platform demands it.
- Show the user the storyboard and the model sheet before painting, as upstream already requires.
