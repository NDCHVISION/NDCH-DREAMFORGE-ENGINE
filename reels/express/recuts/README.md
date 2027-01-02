# Finished-file re-cuts

Edits made on a finished reel, on free routes, without regenerating clips. The scripts are the working
record: paths at the top point at the machine they ran on, so set them before a rerun. Finished files are over
50 MB and are not committed. Until they replace the file on the reel's release, the release holds the OLD cut.

**Every recut must pass `npm run loop:check -- <file.mp4> --strict` and close on its own name before it is shown or scheduled** (`LOOPING.md`, "Recuts").

| Reel | File | SHA-256 | What changed |
| --- | --- | --- | --- |
| 026 II INVENTORY | `026_II_INVENTORY_ndch_reel.mp4` (21.5 s) | `a874184d8d1bcf197e1b661f7eb7cbbc9266246cb974ff76348f836ea234bee1` | See `EDITION_II_026_029.md` |
| 027 II BEARING | `027_II_BEARING_ndch_reel.mp4` (24.7 s) | `1f8da14f87dbfeb01fb9c1a0fa347b0cd566088f8256723e4474840777ab9367` | Same |
| 028 II RUN | `028_II_RUN_ndch_reel.mp4` (21.4 s) | `b7cd84d23d395cb2c891e7505e8e394d38708b35fd5a159e2235b2ae5140411f` | Same |
| 029 II PRESENCE | `029_II_PRESENCE_ndch_reel.mp4` (29.0 s) | `b1220c1a28d1c9b384915b064766fa3c7e6a651da6c70e147b51782747d97552` | Same |
| 031 II SAME IRON | `031_II_SAME_IRON_ndch_reel_v6.mp4` (34.9 s) | `bb55ca6885539c5f52055b976889b841badd0dae35f46d554a6306f3d18f6435` | One locked hand holds the shackle, the key, the ore, then nothing, changing on the words; every fused-finger shot gone. Crucible scene back, key filled on the word. Gemini 5.5 to 8.5. See `031_SAME_IRON/README.md`. |
| 034 ANECHOIC | `034_ANECHOIC_ndch_reel_v4.mp4` (43.8 s) | `caee1c0ff73a9cb7d5f37a70c18e56257a97fdf2ed34a9fd4fa52fb4901a7d8b` | On top of v3: music leaves completely on "The room went quiet" and under "people don't hear silence", with a dry heartbeat alone; the corridor camera only moves in; captions clear of faces and of the gold wedges; phone-lit insert on "the screen for permission"; his eyes on "the presence of you"; the last walk rebuilt from clean frames at half speed with the title inside it, so "when..." cuts back to line one. |
| 035 BACKWASH | `035_BACKWASH_ndch_reel_v4.mp4` (45.6 s) | `2ab578e9ff870c3a16708aad6681556ff277de170af91fe5f3390a44df8d3262` | On top of v3: the synthetic water spout is gone (13 to 25 s is now `clip03_wan_take1` and `take2`, played back and forward: the sea draws back, hits, falls, runs out); a wave closes on him on "home"; title moved into the silence after that line; ending is one push into his back that dissolves to his face; face shine and orange spray held back; music lower under the voice. |
| 036 SOUNDING | `036_SOUNDING_ndch_reel.mp4` (31.4 s) | `382100f38ced82b86469ae81e3ad2400d3d306aee0248d87bab954d0dd87611f` | Full cut, cut 6: Blender cavern, rings lit in 3D on real footfalls, code score, free voice. See `036_SOUNDING/full_cut/README.md`. |

## Gemini reviews of 034 and 035 (Gemini app, Neon, Dec 23)

| Reel | Cut | Hook | Picture | Pace | Story | Sound | Captions | Ending | Overall |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 034 | v3 | 7 | 7 | 6 | 8.5 | 6 | 6.5 | 7 | **6.8** |
| 034 | v4, first pass | 8 | 7.5 | 7 | 8.5 | 6.5 | 7.5 | 7 | **7.5** |
| 034 | v4, final file | | | | | | | | not scored: Gemini returned an error twice |
| 035 | v3 | 6 | 5 | 6 | 7 | 7 | 7 | 5 | **6** |
| 035 | v4, first pass | 7.5 | 6 | 6.5 | 8 | 7 | 6.5 | 7 | **6.8** |
| 035 | v4, final file | | | | | | | | not scored: Gemini declined to answer |

Every blocker from each round was fixed in the next. The release gate only reports on reels before 042. 034 still shows one voice gap (1.7 s) and one
4.6 s opening hold; 035 shows its long pauses, which are where the sea and the title play.

Lessons:

- A title card that stops the picture kills the loop. Put the title inside a moving shot, or in a silence earlier in the reel, and let the last word cut to the first.
- When the script says silence, take the music to zero. A dip reads as a constant bed.
- Before regenerating a bad AI shot, play its saved takes backward and forward. A burst played back is the sea drawing in.
- Captions over a bright pattern need the picture darkened behind the line, not a heavier outline.

**v3 also fixes caption drift** (`docs/CAPTION_SYNC_AUDIT_2026-12-22.md`, PR #618): the published audio had lost its voice pauses, so
captions trailed by up to 2 s. `mix_held_voice.py` puts each spoken line on its own caption, over the same song, from the clean narration on the
release. v2, and the audio-only fixes made on the old picture, are superseded: use v3 only.
