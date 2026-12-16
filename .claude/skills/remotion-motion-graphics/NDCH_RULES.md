# NDCH rules for Remotion work in DreamForge

These override the upstream skill wherever they differ. They bring the repo's own laws
(`TRANSITIONS.md`, `CAPTIONS.md`, `LOOPING.md`, `docs/DREAMFORGE_INVARIANTS.md`) into Remotion.

## Where Remotion fits

- DreamForge reels (`scripts/express-build.ts`) and FREQ videos (`scripts/freq-video.ts`) are **ffmpeg** pipelines.
  Remotion does not replace them. Use it to make pieces those pipelines can take in: hook cards, end-title cards,
  kinetic-type lines, FREQ lyric or visualizer cards, Shorts graphics.
- Work only in `remotion/`. Start from `remotion/src/theme.ts` (the NDCH theme) and `remotion/src/Root.tsx`.
  Never import `remotion/src/SFM_HUD_Overlay.tsx` (old Sankofa overlay, broken import).
- Installing Remotion (`npm install` in `remotion/`) downloads packages and, on first render, Chrome Headless Shell.
  That needs the user's yes first.

## Look

- Palette comes from `remotion/src/theme.ts` only: near-black ground, cream text `#F5F2EB`, gold highlight `#E9C46A`.
  Upstream's purple and cyan palette is not NDCH.
- **Never full black.** The ground is near-black and fades stop at near-black, never `#000`.
- Serif hero type: Cormorant Garamond (the repo's caption font) or the FREQ serif. Classic Roman capitals for titles.
- **No emoji glyphs and no hearts** on screen. Draw any icon in SVG in theme colours. Where a symbol is wanted, use the NDCH symbol asset.
- Keep upstream's craft rules: eased motion only, 2 to 3 properties per entrance, staggered elements, grain and vignette on top.

## Time and joins

- Transitions are 0.5 to 0.8 s, chosen for the moment, never a flash of flat colour (`TRANSITIONS.md`).
- Anything that ends a video fades out at the very end so the loop starts clean (`LOOPING.md`, end-title rules).
- Reels end shortly after the last spoken line. Don't pad a card past what the piece needs.

## Captions and text

- Follow `CAPTIONS.md` / `lib/caption-law.ts`: 108 px bold at 1080x1920 for captions, 28% up from the bottom, at most
  5 words a cue and 2 lines, body contrast at least 4.5:1, highlight at least 3:1.
- Text is the reel's own line. No calls to action, no announcements, nothing that reads as a personal story.

## People

- Casting is diverse (DreamForge casting rule, 2026-12-09): any heritage, majority-group people included, varied across pieces; name each person's complexion or heritage.

## Sizes and audio

- Vertical 1080x1920 at 30 fps for Reels, Shorts and TikTok; 1920x1080 at 30 fps for YouTube long-form.
- FREQ audio is always the `_binaural.wav` master. Any FREQ render that carries audio must pass `npm run freq:qc`
  (the left/right difference has to survive the encode). Prefer rendering cards silent and letting `freq:video` mux.

## Verify

- Upstream's render, still and inspect loop is mandatory. Write renders to `remotion/out/` (git-ignored).
