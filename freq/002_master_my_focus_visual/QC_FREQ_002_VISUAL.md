# QC: FREQ 002 // Visual, the exact upload files

Checked 2026-12-01 on the files in this folder. Targets: about -14 LUFS, true peak at or under -1 dBTP, both binaural carriers intact (349.228 Hz left, 363.728 Hz right, 14.5 Hz beat), cream captions 4.5:1 and gold 3:1 against what sits right around the letters.

| File | Length | Loudness | True peak | Beat (3 windows) | Caption contrast, worst cream / gold | Result |
| --- | --- | --- | --- | --- | --- | --- |
| FREQ_002_MASTER_MY_FOCUS_VISUAL_youtube.mp4 | 216.86 s | -14.1 LUFS | -2.8 dBTP | 14.501, 14.498, 14.500 Hz | 10.78:1 / 8.68:1 (40 moments) | PASS |
| FREQ_002_MASTER_MY_FOCUS_VISUAL_vertical.mp4 | 216.86 s | -14.1 LUFS | -2.8 dBTP | 14.501, 14.498, 14.500 Hz | 12.05:1 / 8.91:1 (40 moments) | PASS |
| FREQ_002_MASTER_MY_FOCUS_VISUAL_cut3m.mp4 | 179.0 s | -14.1 LUFS | -2.8 dBTP | 14.501, 14.500, 14.498 Hz | 11.92:1 / 6.09:1 (40 moments) | PASS |
| FREQ_002_MASTER_MY_FOCUS_VISUAL_short.mp4 | 58.8 s | -14.1 LUFS | -4.6 dBTP | 14.500, 14.500, 14.501 Hz | 14.12:1 / 4.74:1 (30 moments) | PASS |
| FREQ_002_MASTER_MY_FOCUS_VISUAL_hook.mp4 | 17.6 s | -14.1 LUFS | -5.2 dBTP | 14.504, 14.500, 14.498 Hz | 15.82:1 / 10.55:1 (8 moments) | PASS |

Each sung line carries a soft dark halo, so cream and gold still read once the picture turns gold after the drop. The corner tag and mark carry the same halo.

The repo gate (scripts/freq-qc.ts 002) on the YouTube and 3-minute files: READY after review. Codec, 24 fps, AAC 48 kHz, loudness, true peak, stereo and both binaural ears pass; captions match the lyric sheet word for word and sit inside the safe zone. Its one warning is about the Dec 1 post's own vertical cover, not this one (cover_vertical.jpg here is 1080x1920).

Still by hand before posting: one full watch with sound, the one-earbud test, and the covers at thumbnail size.
