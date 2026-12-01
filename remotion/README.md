# remotion/ : NDCH motion graphics and the REALMS music-video template

Remotion (React) compositions for pieces the ffmpeg pipelines can take in: hook cards, end-title cards,
kinetic type, FREQ lyric or visualizer cards, Shorts graphics, and now a full REALMS music video. It does not
replace `express-build` or `freq-video`.

- Skill: `.claude/skills/remotion-motion-graphics/` (read its `NDCH_RULES.md` first).
- Theme: `src/theme.ts`. Fonts load from `public/fonts/` (Cormorant Garamond, OFL), so renders work offline.
- `NdchTitleCard`: starter card, 1080x1920, 30 fps, 5 s.
- `RealmsMV` and `RealmsShort`: the REALMS template below.
- `src/SFM_HUD_Overlay.tsx` is an old Sankofa overlay with a broken import. It is not registered; leave it out.

This folder has its own `package.json`; the root `npm ci` and CI don't touch it. `out/` and `public/realms/` are
git-ignored.

## First run

```bash
cd remotion
npm install
npm run still     # out/title-card.png
```

Remotion downloads Chrome Headless Shell on the first render. Where that download is blocked, install it with
`npx @puppeteer/browsers install chrome-headless-shell@134.0.6998.35` and add
`--browser-executable=<path to chrome-headless-shell>` to every `remotion` command.

## REALMS music video template

One composition, three outputs, rendered locally for $0:

- `RealmsMV`: 1920x1080, the whole song, for YouTube.
- `RealmsVertical`: 1080x1920, the whole song, staged for phones (Reels, TikTok, YouTube vertical).
- `RealmsShort`: 1080x1920, a bar-locked window (usually the final chorus), for Shorts, Reels and TikTok.

What it does:

- **Painted dawn world**, drawn in SVG from the realm's palette and seed: five ridgelines with watercolour edges
  and mist, a sun that rises across the song, light rays, a winding road toward the sun, motes, birds, paper,
  pigment wash and film grain. No images needed. Optional image plates can replace the hills (`realm.json`
  `images`), with slow push-ins and parallax.
- **Follows the song, sparingly.** Each section has its own state (how high the sun is, camera push and pan, rays,
  motes, how lit the road is), and the big changes land on section changes. Within a section the light answers only
  the hits the realm chooses (bar downbeats by default): rays swell, the road lights one step per bar through a
  pre-chorus and runs with light in a chorus. It should feel like a world being born, not a visualizer.
- **Shares the engine, not the look.** Each realm's `mv/realm.json` sets its palette and seed, and a `look` block
  sets which hits it answers and how hard (`accents`, `accentStrength`), how much the camera breathes (`drift`),
  caption weight and case, and how each frame is staged (`vertical`/`landscape`: horizon, sun position, caption
  height). The 9:16 is staged for its own frame, never cropped: a lower horizon and the words in the open sky
  above the hills, clear of the road and the platform buttons.
- **Or a rendered picture plate** (`realm.json` `"world": "video"`), for a realm drawn somewhere else, such as
  001 Abundance, which is cut paper from the animate skill. Set `plates: {full, vertical}` to the two picture-only
  MP4s (repo-relative; prep copies them into `public/realms/`), `fps` to the plates' rate (24 or 30), and
  optionally `plateBright` (0 to 1, how bright the plate reads, which deepens the soft pool behind the captions)
  and `titleExit` (seconds the title card holds). On a busy plate, `titleScrim` (0 to 1) lays a soft pool of
  `palette.night` behind the hero title so the protocol lines stay readable. Captions, the flat mark, the title card or corner tag and the
  loop crossfade are laid over the plate; the dawn world, its transitions and image plates are not drawn. The
  plate brings its own staging, so the 9:16 plate must be staged for 9:16 too, never a crop of the 16:9.
- **Tailored transitions** at every section change (0.5 to 0.8 s, never black): dawn-breath into the first verse,
  ink-wash into later verses, road-light into a pre-chorus, sunburst into a chorus, drift into a break,
  breath-out into the bridge, impact on the final chorus, settle into the outro.
- **Lyric captions** synced word by word, house caption law (CAPTIONS.md): at most 5 words a cue, 2 lines,
  cream with gold hook words, dark halo. Echo lines in brackets render as italic gold.
- **Hook in the first 2 s**: the full video opens with the title already moving on frame one; the Short opens
  on the final-chorus impact with the hook line.
- **Clean loop**: the last 0.7 s crossfades back to frame one, with no caption across the loop point
  (LOOPING.md).

- **NDCH Realms branding** on every realm: the series line reads as `series` in `realm.json` ("NDCH REALMS").
  The full emblem (`public/brand/ndch-logo.png`) appears only on the title card. After that a flat mark
  (`public/brand/flat/`) stays small and quiet in a corner the lyrics never use: bottom-right in 16:9, top-left
  in 9:16 (the sun rises through the centre). It is gold while the sky is dark and cross-fades to cream before
  the sky turns gold (`realm.json` `mark`: `dark`, `bright`, `brightFrom` seconds, `fade`, `opacity`).
  On the Short it sits inline before "NDCH REALMS · 004 · GENESIS". `"mark": false` turns it off.
- **Title line**: `realm.json` `subtitle` sits small under the realm name on the open, for example
  "DreamForge · 9 Hz alpha · 🎧 best with headphones".
- **Readable captions on a bright sky**: every caption has a soft dark pool and shadow behind it that grows with
  the scene's brightness, and the words not yet sung stay at 60% opacity or more once the sky is bright.

### Brand palette per realm

The NDCH colours are black `#1A1A1A`, gold `#C6A94F`, bone `#F5F2EB` and crimson `#DC143C` (`BRAND` in
`src/realms/types.ts`). Each realm plays with them instead of using all four evenly:

- One **hero** brand colour and one **support** brand colour, set in `realm.json` `brand`, plus at most one
  **guest** colour that belongs to that realm alone.
- Bone carries the lyrics (`palette.type`), black is the ground (never pure `#000`), and crimson is rare: only
  `palette.pulse`, the one payoff hit. The impact ring into the final chorus uses it.
- `palette.skyHigh` and `palette.light` replace the stock blue-sky sunrise, so a realm can stay inside its own colours.
  The watercolour wash is luminance only, so it never adds colours the palette didn't ask for.

Genesis: gold hero, black support, no guest. The world starts in near-black, gold light dawns and spreads through
the song, and crimson appears once, on the final-chorus payoff.

### Per song: audio, lyric timing, `realm.json`

From the repo root, for `realms/tracks/NNN_NAME/` (with `songs/` and `lyrics.txt`):

1. **Time the lyrics.** `python remotion/scripts/realms_align.py realms/tracks/NNN_NAME` writes `mv/timing.json`.
   Needs `pip install pocketsphinx` and ffmpeg. If a section drifts in the preview, put its start time in
   `mv/sections.json` (for example `{"Verse 2": 90.6}`) and run it again.
2. **Write `mv/realm.json`**: number, realm, title, bpm, hook words, seed, palette, its `look`, the Short window
   (`"short": {"start": <seconds to open on>, "bars": 10}`, or `"end": <seconds>` for an exact length such as
   59 s; both snap to the beat), the `subtitle`, the `mark`, and `release` (`gainDb` for the final mix, and the
   `cut3m` and `hook` windows as `{start, end, fade}` in seconds, plus an optional `gainDb` for a window that measures quieter than the whole song). Both reel windows start on the first sung hook
   line, never on the intro or a title card (GROWTH_PLAYBOOK.md); `hook` runs 15 to 25 s. Copy `004_GENESIS/mv/realm.json` and change the palette and look, so the new realm
   doesn't read as Genesis recoloured.
3. **Prepare.** `npm run realms:prep -- NNN` from the repo root, or `cd remotion && npm run realms:prep -- ../realms/tracks/NNN_NAME` (beats, loudness bands,
   sections and lyrics into `public/realms/NNN_NAME/song.json`). Run again after any change to `realm.json`.
4. **Check it.** `npm run studio`, or stills:
   `npx remotion still src/index.ts RealmsMV out/check.png --frame=1700 --props='{"trackId":"NNN_NAME"}'`.
5. **Prove it small first.** Render the Short (about 23 s, opens on the payoff) and the same window in 16:9 with
   `--frames=<start*30>-<end*30>` on `RealmsMV`, judge those, and only then render the whole song.
6. **Render the picture masters**, muted and near-lossless (`--crf=12`), because one finishing encode follows:
   `npm run realms:render -- out/NNN_full_master.mp4 --crf=12 --props='{"trackId":"NNN_NAME"}'`,
   `npm run realms:vertical -- out/NNN_vertical_master.mp4 --crf=12 --props='{"trackId":"NNN_NAME"}'` and
   `npm run realms:short -- out/NNN_short_master.mp4 --crf=12 --props='{"trackId":"NNN_NAME"}'`, then the two
   reels, which render their own window: `npm run realms:cut3m -- out/NNN_cut3m_master.mp4 --crf=12 --props=…`
   and `npm run realms:hook -- out/NNN_hook_master.mp4 --crf=12 --props=…`. `bash scripts/realms-render.sh NNN_NAME
   [chrome-headless-shell]` renders all five that way, one after the other. Frame one already shows the sung
   hook line with motion; the series tag sits small in the top-left corner, and the last frames fade back into
   frame one (never black). Everything renders at 30 fps unless `realm.json` sets `"fps": 24` (the only other rate allowed).
7. **Finish each file** with the release audio:
   `node scripts/realms-mux.mjs NNN_NAME <full|vertical|cut3m|hook|short> <master>.mp4 <mix>.wav <stem>_<youtube|vertical|cut3m|hook|short>.mp4`,
   where `<stem>` is the mix's file name without `.wav` (`realms/README.md`, Labeling). For `cut3m` and `hook`
   the audio starts at the window's start and fades out over its `fade`; the picture is used as rendered. This one encode does everything
   a platform needs: H.264 in standard video colour (yuv420p, TV range, BT.709, so phones neither wash out nor
   crush the gold), the mix raised by `release.gainDb` to -14 LUFS, AAC 320 kbps at 48 kHz, and faststart.
   The label itself goes in titles, descriptions and post copy, not on screen.
8. **Release check**, from the repo root, on the exact files you will upload:
   `npm run realms:qc -- NNN --youtube <…_youtube.mp4> --vertical <…_vertical.mp4> --cut3m <…_cut3m.mp4> --hook <…_hook.mp4> --short <…_short.mp4>`.
   It runs the FREQ gate (loudness, true peak, AAC, binaural tones and ears, post copy, covers) plus frame size,
   colour range, frame rate (24 or 30 only), each cut's length, that `cut3m` and `hook` open on the hook line, and the captions against `lyrics.txt`, and writes `renders/realms/QC_REALMS_NNN.md`
   plus one `realms/tracks/NNN_NAME/qc/<file>.report.json` per file (its SHA-256, the commit, the song.json used, every check).
   The files can also be given without flags when their names end in `_<role>.mp4`. Post only on READY, after the by-hand list at its end.
9. **Record the run** (`realms/README.md`, Reproducing a render): commit `npm run realms:prep -- NNN --save`'s `mv/song.json`
   and the `qc/` reports, and attach the five MP4s to the draft release `realms-NNN`, never to git.

Render speed on a 4-core cloud box with software graphics: about 0.35 s a frame. Measured on Genesis: the 23 s
Short took about 4 minutes, so a 3.5-minute song takes roughly 30 to 35 minutes. A desktop is faster; raise `--concurrency` to the core count.

`realms-prep` analyses a WAV or FLAC master in `songs/` before an MP3, and the studio preview plays it.
