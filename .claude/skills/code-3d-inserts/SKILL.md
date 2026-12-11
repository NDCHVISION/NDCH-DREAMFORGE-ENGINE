---
name: code-3d-inserts
description: >-
  Code-only 3D and line-art reel inserts rendered free with three.js and HyperFrames: a 3D exploded view with labelled parts (exploded-view), a hairline tree growing from one dot (line-tree), hairline steps with a climbing dot (line-steps), and on request a low-poly vignette. In DreamForge, use for NDCH reel hooks and inserts, anatomy/teardown shots, FREQ and REALMS Shorts hooks, MOTICLIPS ascent beats and end scenes. Read NDCH_RULES.md in this folder first: the engine is fetched on demand and setup installs packages.
---

# code-3d-inserts (DreamForge wrapper)

Free, code-only 3D and line-art clips for reels, the format from the "make your agent make 3D animated videos" reel the owner shared. Each clip is a small JSON spec rendered to a 1080x1920, 30 fps MP4 plus a contact sheet with Instagram's safe area marked. No footage, no generation credits.

This folder is a thin wrapper. The engine and its full instructions live upstream and are fetched on demand.

## Steps

1. Read `NDCH_RULES.md` in this folder. Its rules override the upstream defaults, and it maps the NDCH names (exploded-view, line-tree, line-steps) to the upstream skills.
2. Ask the user before the first fetch and setup on a machine. Then run:

   ```sh
   node .claude/skills/code-3d-inserts/scripts/fetch_upstream.mjs
   bash .claude/skills/code-3d-inserts/upstream/kit/setup.sh
   ```

   Never run upstream's `install.sh`.
3. Read `upstream/skills/<skill>/SKILL.md` for the spec format and write the spec in the reel's folder with NDCH words. Then run `python3 .claude/skills/code-3d-inserts/scripts/make_insert.py <look> <spec.json>` (look: exploded-view, line-tree, line-steps, low-poly). It applies the NDCH templates in `templates/` (gold and cream on near-black). Use `--snap 3.8` for a quick frame first.
4. Check the contact sheet against `NDCH_RULES.md`, then hand the clip to the reel's pipeline for audio, transitions, the brand mark and QC.

## Creative uses

`CREATIVE_USES.md` is the menu: what each look says, where it fits in a reel's pacing map (hook, pattern break, the argument shown, the valley, the end), and ideas for NDCH reels, MOTICLIPS, FREQ, REALMS and THE RECALL. When planning any reel, read it and offer an insert where one would land harder than a generated shot. It is always an option, never a requirement.

Proven 2026-12-10 (`docs/code-3d/LESSONS_FIRST_TEST.md`): both looks render in the cloud workspace, with NDCH palette versions in `templates/`.

**Best for:** anatomy hooks that win the first second, compounding and ascent metaphors, clean end scenes. Not for figures with faces or long story films: use `animate`, `anidoodle` or THE CIRCUIT for those.
