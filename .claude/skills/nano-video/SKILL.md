---
name: nano-video
description: On trial. Write a one-off coded video shot (C++, Blender, Three.js, GLSL, Python 2D) with the least code and the fewest turns, at NDCH's 1080x1920 standard. Use for a coded insert or scene when no existing animation skill has the look, or when the user asks for the nano way. Not for captions, lyric videos, faces or full reels.
license: Apache-2.0
metadata:
  origin: Adapted and trimmed from nano-code2video in NVlabs/nanolize (Apache-2.0). See SOURCE.md for what changed.
---

# Nano video (trial)

Most of what a coded shot costs is the number of turns, each re-reading everything before it, not the code. So: decide first, write once, look at one sheet, fix once, render once.

Hub rules win over this file (`DIRECTION.md`, `CAMERA.md`, `LOOPING.md`). Check `.claude/skills/ANIMATION_SKILLS.md` first: if a skill there has the look, use it.

## 1. Decide before writing

- Fix the spec as constants: 1080x1920, fps, seconds. Exact frame count.
- Write every beat as **one table**: time, camera, light, subject. One loop reads it. Never a function or file per beat.
- Name the first frame. It is already moving and it is the strongest image (rule 35).

## 2. Files

- One scene file and one `render.sh`. An audio file only if the shot makes its own sound; normally it is silent and the hub adds audio.
- No config layers, no extra tools, no vendored libraries. Shared helpers (ease, mix, noise, camera) once at the top.
- The scene takes a list of times and returns just those frames, so stills never need a second code path.
- Fixed random seeds. The same code gives the same file.
- Errors stop the run: `set -euo pipefail`, nothing swallowed.
- Short is not cryptic. One plain comment on the beat table and on anything a later agent must not break.

## 3. Turns

1. One command to check the tools.
2. Write the scene.
3. **One contact sheet** of 6 to 8 beats, looked at once. List every fault, then fix them in one edit.
4. A second sheet, plus one frame at full size. Small sheets hide blocky texture and rough edges.
5. **One full render**, waited on, not polled.
6. One check: `ffprobe`, `scripts/motion_profile.py`, a final sheet.

If the second sheet still isn't good, the idea or the engine is wrong. Say so instead of polishing.

## 4. Never trade away

Compact code is not a plain picture. Spend what you save on light, texture and movement. Final encode CRF 18 or lower. No text in the shot: captions and logo come from the hub. Then `cinetic`, `gemini-review` in context and `hub-verify`, as for any shot.

## 5. Log it

Add a row to `docs/nano-video/TRIAL.md` until the trial is decided. If the user decides against it, delete this folder.
