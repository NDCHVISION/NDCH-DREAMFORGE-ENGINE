---
name: cpp-3d-styles
description: >-
  Cinematic, code-only 3D shots from a library of 630 C++ film styles (forge sparks, lighthouse beam in sea fog, moonlit silhouettes, summit fly-throughs, luxury product light, circuit macros), rendered free and natively vertical. In DreamForge, use for NDCH reel hooks and inserts, REALMS and FREQ scene shots, MOTICLIPS beats, and B-roll for the NDCH Finance, Tech and Luxury channels. Start from SHORTLIST.md (the NDCH-fit styles). Read NDCH_RULES.md in this folder first: the engine is fetched on demand.
---

# cpp-3d-styles (DreamForge wrapper)

Free 3D film shots written in C++. Each upstream style is a working six-second scene (144 frames, 24 fps) with a recipe for the look and the code that made it. The renderer takes any width and height, so a reel shot is drawn natively at 1080x1920, not cropped from 16:9. No footage, no generation credits, no GPU.

This folder is a thin wrapper. The engine and the full style library live upstream (MIT) and are fetched on demand.

## Steps

1. Read `NDCH_RULES.md`. Its rules override the upstream skill, including upstream's review step.
2. Pick a look from `SHORTLIST.md`: 16 styles chosen for the NDCH register, each mapped to where it lands (reels, REALMS, FREQ, MOTICLIPS, the faceless channels). Go outside the shortlist only when the user asks or none fits; then run `python3 upstream/skills/code-to-video-cpp/scripts/styles.py find "<material, light, movement>"` and screen the result against `NDCH_RULES.md`.
3. Ask the user before the first fetch on a machine. Then run:

   ```sh
   node .claude/skills/cpp-3d-styles/scripts/fetch_upstream.mjs
   ```

   Needs clang++ (C++20), ffmpeg and Python 3.9+. Nothing to install.
4. Snap first. Two or three vertical stills, a few seconds each:

   ```sh
   python3 .claude/skills/cpp-3d-styles/scripts/render_style.py 569 renders/cpp-3d/ndch_<reel>_<shot>.mp4 --snap 30,76,120
   ```

   Portrait keeps the original vertical field of view, so the frame is tighter than the 16:9 original. If the subject is cut, copy the study into the reel's folder (`reels/<NNN>/inserts/study-<N>/`) and pull the camera back or widen its field of view in the C++ (the entry points are in the study's `README.md` and `styles.py code <N>`).
5. Adapt, do not repost. Carry the technique to the reel's own subject, palette and timing in the study copy, following upstream's `references/filmmaking.md` for direction. Keep the hub's timing rules (downbeats, `TRANSITIONS.md`, `LOOPING.md`).
6. Render and check:

   ```sh
   python3 .claude/skills/cpp-3d-styles/scripts/render_style.py 569 renders/cpp-3d/ndch_<reel>_<shot>.mp4 --study reels/<NNN>/inserts/study-569
   ```

   You get a silent MP4 (CRF 16, 24 fps, bt709) and `<name>.sheet.jpg` with the Reels/TikTok safe area in gold. Check the sheet, then run `gemini-review` on the shot in context and `hub-verify` before a PR.
7. Hand the shot to the reel's pipeline for audio, transitions, captions and the brand mark.

## When to reach for it

- A hook that has to land "damn" in the first second: the forge strike, the match flare, the snare crown in black and white.
- A REALMS or FREQ scene that wants physical, lit 3D (a lighthouse beam in fog, a summit at sunrise, stars breaking on a lake) without paid video generation.
- Product-grade B-roll for NDCH Luxury (watch light, black-on-black), Tech (circuit macro, wireframe) and Finance (capital-flow globe, chaos attractor).

**Not for:** faces and acting (THE CIRCUIT, `animate`), hairline line art and labelled teardowns (`code-3d-inserts`), painted looks (`anidoodle`, `huashu-art-motion`).

Proven 2026-12-15: see `docs/cpp-3d-styles/LESSONS_FIRST_TEST.md`.
