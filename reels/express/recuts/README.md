# Finished-file re-cuts

Edits made on a finished reel, on free routes, without regenerating clips. The scripts are the working
record: paths at the top point at the machine they ran on, so set them before a rerun. Finished files are over
50 MB and are not committed. Until they replace the file on the reel's release, the release holds the OLD cut.

| Reel | File | SHA-256 | What changed |
| --- | --- | --- | --- |
| 034 ANECHOIC | `034_ANECHOIC_ndch_reel_v3.mp4` | `5dbce14b9ba446f7d8ca1c51f06cdc3dc6d5507f336b61c0989fb5fcdf57f349` | Corridor man given the same hair and dark trousers as his other shots; captions 0 to 37 s re-set; punch-ins on the spoken words; phone-light flicker in the opening; ghost title under the end card removed. |
| 035 BACKWASH | `035_BACKWASH_ndch_reel_v3.mp4` | `a5ec956613a70ddc2ecaf1b6a8309afc041025b2b3971e6dd6dfa95d4819c6d4` | 14 to 25 s rebuilt from saved takes (`clip03_wan_take2` gold burst, `collision_wan_take2`), which removes a frozen stretch at 23.6 to 25 s; punch-ins; drip under his chin removed; orange object painted off the pier; quiet surf added under the breaks. |
| 036 SOUNDING | `036_SOUNDING_ndch_reel.mp4` | `abfaf68134aacd28fa856f9075c78d5d7f550430557618f542208bb50549d342` | Full 30 s cut: Blender cavern, rings lit in 3D on real footfalls, code score, free voice. See `036_SOUNDING/full_cut/README.md`. |

**v3 also fixes caption drift** (`docs/CAPTION_SYNC_AUDIT_2026-12-22.md`, PR #618): the published audio had lost its voice pauses, so
captions trailed by up to 2 s. `mix_held_voice.py` puts each spoken line on its own caption, over the same song, from the clean narration on the
release. v2, and the audio-only fixes made on the old picture, are superseded: use v3 only.
