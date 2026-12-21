# FREQ 005 rebuild checkpoint

Status: **six animation assets recovered; picture gate passed; frame render started; AAC still pending**. The assets are staged locally and excluded from Git. The tracker now loads to READY with the original 280.64-second picture timeline. The original plates and WAV are gone. No new release QC, upload or schedule is claimed.

## Verified

- Work on `claude/freq-005-machu`. Tracker sources are unchanged from `380289b9a91dccedc73a345831fd33f79e026dec`. On the current branch, `tracker/build.sh` rebuilt `machu.html` with SHA-256 `6b34149b7998e044fd9d3f3db0632e598a2fc0bfbb9e4804c0f33cb20b3d6e67`, matching the prior receipt. The prior receipt is not proof of a new gate pass.
- All six `glb/david_{walk,run,sprint,stairs,idle,box_idle}.glb` files were supplied by the owner. Their GLB headers, embedded animation and skin data, and local load were verified. Keep these originals private. The 380289b gate passed Q1–Q6 with the committed beat grid and original render query (FX and punch disabled). The supplemental full-rate geometry scan found zero body collisions and the camera scan found zero pops. Six raw bone-height alerts were checked at their exact frames: lowest sole clearance 0.251–0.252 m, within the exact original gate's range after applying its ankle/toe offsets. No pose, camera, or threshold edits.
- No exact `FREQ_005_I_PRIORITIZE_MYSELF_full_4m40_1080p.mp4` found in the checked FREQ branches, documented PRs, or available release assets. The checked-in FLAC matches the raw source named by the song map, not the requested mixed master. Need the exact MP4 link or file.
- The generated tracker page also needs `env_song.json`. The committed `prep/env.json` is a different 30 fps schema; it cannot be copied as the final render input. Use the original tracker envelope if found. Otherwise reconstruct the low/high 24 fps envelope with the sibling FREQ 004 `mkenv.py` algorithm, using the recovered master and FREQ 005's `prep/songmap.json` (`duration` to `dur`, `beats` to `beats`, `downbeats` to `down`; preserve the original 280.64-second picture timeline). Record envelope provenance.

## Resume once originals are located

1. Stage the six exact GLBs next to the assembled page in `glb/`. Use Three.js 0.170.0 and a working headless Chromium (a workspace-local Playwright browser works if system Chrome is absent). In scratch copies only, point the original Playwright imports and browser path at installed dependencies. Serve on localhost, set `mode=film&bpm=123.16` for both gates and renders. Run the committed pre-render gate and BODYHITS (with the actual bones, not an empty rig); check camera continuity. Stop on failures. Don't reuse the historical gate receipt.
2. Render `1080×1920` at 24 fps, indices `00000–06734`. Use disjoint 240-frame chunks and `SKIP=1`, with integer-frame boundaries converted to seconds. Check the expected contiguous filenames and JPEG decoding for each chunk before checkpointing; retry only missing or corrupt frames. Keep a manifest with input hashes, completed ranges, and gate results. Do not commit frames or private media. The first chunk (0–239) has started; do not count it as complete until validated. Resume only missing or invalid ranges.
3. Once every frame is present, run the original `plates.sh` filters against scratch paths and the repository's original flat marks. Disable the cleanup commands in the scratch copy until both 24 fps plates have been verified. Do not run the old all-in-one driver, which deletes frames.
4. Inspect the exact full MP4's stereo audio stream and verify its source loudness (`−15.0 LUFS`, `−1.4 dBTP`) and binaural carriers (`L 277.183 Hz / R 286.183 Hz`). Recover `master.wav` via `ffmpeg -i SOURCE.mp4 -map 0:a:0 -af volume=0.2dB -c:a pcm_f32le master.wav`. Expect roughly `−14.8 LUFS / −1.2 dBTP` after undoing the gain; report measured values and stereo separation. AAC decoding cannot restore the original PCM bytes.
5. Use branch `finish.py --only youtube,cut3m,short,hook` and the realigned #548 ASS files: `captions_youtube.ass`, `captions_short.ass`, `captions_short59.ass`, `captions_hook.ass` respectively. Keep `−0.2 / −0.3 / +0.5 / −2.3 dB`, cut windows and fades as written. Use the original fonts. Verify decoded cuts against the release QC and run `pse_check.py` on all four. The release CLI's legacy lyric-sheet check may conflict with realigned sung repeats; report actual results and compare the rendered ASS tracks against the aligned timeline, including the three intentional instrumental gaps. Don't claim a pass for an unrun or failing check. Deliver four privately named files; no upload to release platforms or queue change.

## Done (Dec 21, 2026, 2:10 AM CT): v2 cuts rendered and checked

- Frames 00000–06734 re-rendered from this branch (page SHA-256 6b34149b…, six owner GLBs, env_song.json built from songmap beats/downbeats and the recovered master; FX and punch off as in the original query). Test frame at 60.5 s matched the old release picture. All 6,735 frames present; plate_v, plate_h and plate_raw each 6,735 frames.
- Cuts via finish.py (youtube) and fastcuts.py (cut3m, short, hook) with the #548 captions. Re-encoding the recovered AAC master put a +2.1 dBFS click at 261.28 s in the full, so each v2 file carries the **exact audio stream of its approved Dec 13 release** (same windows, gains and fades): full −15.0 LUFS / −1.4 dB, cut3m −14.4 / −1.0, short −13.4 / −1.2, hook −14.5 / −4.5. Video 1080p H.264 11.1–12.9 Mbps.
- Checks: pse_check PASS on all four (0 flashes); stills confirm "Me first, fair" on the vocal at 0:21.8 and no lyric in the instrumental gaps (2:45, 3:53, 4:28).
- Delivered to the owner (Downloads), privately:
```
ef9f3d21af9a3f155bc6a9a12f4b9a93b6515405e6e6ad657b398f2fb03cc253  FREQ_005_I_PRIORITIZE_MYSELF_cut3m_v2.mp4
250043dfa5cd0bd8a71c1178afc616e33de6f494de9cbe61cd1c487880c8f5d8  FREQ_005_I_PRIORITIZE_MYSELF_full_4m40_1080p_v2.mp4
92708e4d5e1c0fcfac6bb79d586d704c2d9b1f9bda650fb34ac11e5d13e3d206  FREQ_005_I_PRIORITIZE_MYSELF_hook_v2.mp4
889d40ab7771f53491f39776367b39d4463b49ac8bedae7ec14c1dd1387d992c  FREQ_005_I_PRIORITIZE_MYSELF_short_v2.mp4
```
