# remotion/ : NDCH motion-graphics cards

Remotion (React) compositions for pieces the ffmpeg pipelines can take in: hook cards, end-title cards,
kinetic type, FREQ lyric or visualizer cards, Shorts graphics. It does not replace `express-build` or `freq-video`.

- Skill: `.claude/skills/remotion-motion-graphics/` (read its `NDCH_RULES.md` first).
- Theme: `src/theme.ts`. Starter composition: `NdchTitleCard` (1080x1920, 30 fps, 5 s).
- `src/SFM_HUD_Overlay.tsx` is an old Sankofa overlay with a broken import. It is not registered; leave it out.

## Status

Not installed and not yet rendered. This folder has its own `package.json`; the root `npm ci` and CI don't touch it.

## First run (needs the user's yes: it downloads packages and Chrome Headless Shell)

```bash
cd remotion
npm install
npm run still     # out/title-card.png, look at it
npm run render    # out/title-card.mp4
```

`out/` is git-ignored.
