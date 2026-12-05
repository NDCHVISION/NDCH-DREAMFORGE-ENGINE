# FREQ 002 // Visual: Master My Focus in cut paper

A second FREQ 002 video in the cut-paper motion style, set against the gold-vein visualizer that went up on Tue Dec 1. Same song (take A, 3:37), same verified Lucid Commander audio (14.5 Hz beat). Only the picture changes, so the two posts can show which direction FREQ should take.

Posting: the owner said yes to Fri Dec 4, 7:00 AM CT on YouTube, Instagram (as a Trial Reel), TikTok and Facebook. On Dec 4 Claude filled the composers and the owner adds the video and cover and presses Post; nothing is scheduled by Claude. Check each platform for what is live before reading the test. It is an A/B test, not a replacement: the Dec 1 posts stay up untouched on every platform.

How it was made, every decision and the posting day: [PROCESS.md](PROCESS.md).

## The story

| Song time | Picture |
| --- | --- |
| 0:00 | Night. He climbs a stone stair up a mountain toward a temple with one lit window. |
| 0:15, 0:32 | Each sung "up" lights the next step gold; the last hits flare the temple. |
| 0:36 | Mist carries him up a higher flight, close behind him. The up lines light it again. |
| 1:12 | The last flight; the whole path behind him glows. The camera pushes into the temple's light. |
| 1:30 | Inside: he sits before a stone wall with one lantern. The ups crack the wall with gold. |
| 1:46 | Silence: the lantern goes out and a gold thread stays (never full black). |
| 1:47 | The drop: the wall bursts open in gold and he rises. |
| 2:05 | Close on him, rim-lit; every "up" punches in. |
| 2:25 | Gold fades into dawn on a ridge: wide, close, then a pan across the peaks. |
| 3:19 | Dusk, and mist carries him back to the foot of the night stair. The last frame is the first frame, so it loops. |

Transitions are 0.5 to 0.8 s mist drifts and light dissolves; the drop is a hard cut on the beat. No framing holds still for more than about 20 s.

## Files

Where each file is:

- **In this folder:** both covers, [look_test/](look_test/) (the five stills and contact sheet the owner picked from), and the short and hook cuts in [cuts/](cuts/).
- **Over 50 MB, so not committed:** the youtube, vertical and cut3m cuts. They go on the GitHub release `freq-002-visual` (assets named exactly as below). Until that release exists they are in the Claude Duet project files at `freq/002_master_my_focus_visual/`, with the other files.
- SHA-256 sums for all five cuts are in [PROCESS.md](PROCESS.md#sha-256).

| File | What | Use |
| --- | --- | --- |
| `FREQ_002_MASTER_MY_FOCUS_VISUAL_youtube.mp4` | 1920x1080, full song, opens on a title card | YouTube |
| `FREQ_002_MASTER_MY_FOCUS_VISUAL_vertical.mp4` | 1080x1920, full song | archive, Facebook if a full vertical is wanted |
| `FREQ_002_MASTER_MY_FOCUS_VISUAL_cut3m.mp4` | 1080x1920, 2:59 from 0:36.6, opens moving on the hook | Instagram, TikTok, Facebook reel |
| [`FREQ_002_MASTER_MY_FOCUS_VISUAL_short.mp4`](cuts/FREQ_002_MASTER_MY_FOCUS_VISUAL_short.mp4) | 1080x1920, 58.8 s from the drop | YouTube Short (optional) |
| [`FREQ_002_MASTER_MY_FOCUS_VISUAL_hook.mp4`](cuts/FREQ_002_MASTER_MY_FOCUS_VISUAL_hook.mp4) | 1080x1920, 17.6 s, the drop to the gold "up!" | Story or teaser (optional) |

Captions are the exact sung words, retimed from this track's own `captions_full.ass` and `captions_youtube.ass`. Each sung line gets a soft dark halo under it, so cream and gold still read where the picture turns gold after the drop; on the night scenes it vanishes into the dark. Reels dissolve back into their own first frame so the platform loop is seamless.

## Rebuild

No packages to install: Python 3 with Pillow and NumPy, ffmpeg with libass, and Node 22 for the audio.

```bash
# audio: the verified binaural master (all checks must say ok)
node --experimental-strip-types scripts/freq-binaural.ts 002 freq/tracks/002_MASTER_MY_FOCUS/songs/master_my_focus_take_a_3m37.flac --out renders/freq

cd scripts/freq_cutpaper
python3 preview.py /tmp/v.jpg v 0 15.9 40 92 107.6 150 216.8   # framing check
python3 render.py v renders/plate_v.mp4                          # about 15 min on 4 cores
python3 render.py h renders/plate_h.mp4
python3 make_cuts.py renders ../../renders/freq/FREQ_002_MASTER_MY_FOCUS_binaural.wav out
python3 covers.py ../../freq/002_master_my_focus_visual 113

# QC on the exact upload files
python3 qc_binaural.py out/FREQ_002_MASTER_MY_FOCUS_VISUAL_cut3m.mp4        # both carriers, one per ear, 14.5 Hz apart
python3 qc_contrast.py out/FREQ_002_MASTER_MY_FOCUS_VISUAL_cut3m.mp4 out/_work/v_36.60_215.60.ass   # cream 4.5:1, gold 3:1
```
