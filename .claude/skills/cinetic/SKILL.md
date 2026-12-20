---
name: cinetic
description: >-
  Frame-accurate pace and delivery tools from cinetic Studio (MIT), adapted for NDCH: a check of the exact file that will be posted (loudness, decoded true peak, stereo, colour tags, a still opening, long still passages, straight cuts) with a rhythm map of motion peaks and valleys against the captions; a Suno take shootout (every take against the same picture at matched loudness); side-by-side comparison of two hooks or transitions; and frame-by-frame study of a reference reel. In DreamForge, use before every release (reels, Shorts, MOTICLIPS, THE RECALL, FREQ, REALMS, the Finance/Tech/Luxury Shorts), when picking a song, when planning or tearing down a hook, and when designing a transition. Read NDCH_RULES.md in this folder first: the engine is fetched on demand.
---

# cinetic (DreamForge wrapper)

From the justinmendez.ai reel the owner shared on 2026-12-19 (cinetic, #2 on GitHub trending that morning). The part worth taking is not cinetic's film maker (Remotion launch films for software, wrong register for NDCH) but the deterministic review tools in its Studio: they measure what a viewer sees and hears in the decoded file, frame by frame. The hub already has Gemini watching renders (`gemini-review`) and a release gate on captions, holds and stalls (`lib/release-gate.ts`). cinetic adds what neither covers: the delivered file's technical spec, and a picture of the reel's rhythm.

This folder is a thin wrapper. The Studio scripts are fetched on demand at a pinned commit.

## Steps

1. Read `NDCH_RULES.md`. Ask the owner before the first fetch on a machine, then:

   ```sh
   node .claude/skills/cinetic/scripts/fetch_upstream.mjs
   python3 -m pip install --break-system-packages numpy scipy opencv-python-headless
   ```

   Needs ffmpeg and ffprobe. `skia-python` and `uharfbuzz` are only for cinetic's lettering and compositing (`CREATIVE_USES.md` 5 and 6).
2. **Check a finished file** (before every PR that ships a render, alongside `gemini-review` and `hub-verify`):

   ```sh
   python3 .claude/skills/cinetic/scripts/ndch_check.py FINAL.mp4 --kind reel --srt captions.srt --out renders/cinetic/<id>
   ```

   Check the file that is posted: on an Express release that is `<ID>_FINAL.mp4` (after the end card and `master-final.sh`), never a `reel-*.mp4`, which is an intermediate render. The first trial made that mistake.

   `--kind` is reel, short, moticlips, recall, freq or realms (freq and realms fail on mono, since binaural needs two channels). REALMS long-form: add `--size 1920x1080`. It writes `report.md`, `rhythm.png` and contact sheets, and exits 1 on any FAIL. Read every flagged sheet muted before changing anything: a flag is a place to look, not a verdict.
3. **Pick a song**: `take_shootout.py --picture <rough cut> <takes...> --out renders/cinetic/<id>-takes`, then open `index.html` on the owner's computer. Up to eight takes; the room holds copies of the recordings, so it never goes in the hub or online. The pick is the owner's; log it in the reel's `takes.json`.
4. For hook and transition design, see `CREATIVE_USES.md`.

## What the first trial found

`docs/cinetic/TRIAL_2026-12-19.md`: the check on 035 BACKWASH and 034 ANECHOIC, with its correction: the end card was turning 24 fps reels into 30 fps judder (fixed in `scripts/end-card.ts`).
