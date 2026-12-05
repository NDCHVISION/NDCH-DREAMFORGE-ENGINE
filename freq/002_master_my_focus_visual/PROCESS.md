# FREQ 002 // Visual: how it was made

The full record of how the cut-paper FREQ 002 video was planned, built, checked and readied for posting, Nov 30 to Dec 5, 2026. Anyone picking this up (a later FREQ, a rebuild of 001 or 002 in the v2 engine, or the 7-day A/B read) should be able to start here.

## Why it exists

FREQ 002 "Master My Focus" went up Tue Dec 1 (TikTok Mon Nov 30) as the gold-vein pulsing visualizer. The owner asked whether to post FREQ 002 again in motion art. The answer was yes, as a test: same song, same audio, same hour, same hashtags, only the picture and the caption's middle lines change. Their words on Dec 1: "we decided to do a/ b testing so n replacing, seeing which gets more feedback". So it is an A/B test, not a replacement. The Dec 1 posts stay up exactly as they are on every platform: no delete, edit, re-cover, unpin, and this one is not pinned over them while the test runs.

## Decisions, in order

| When | Decision | Who |
| --- | --- | --- |
| Dec 1 | Build it ("Build the 002 visual"). Name: FREQ 002 // Visual. Concept and look-test stills first, full render only after a pick. | Owner |
| Dec 1 | Look test approved ("Yes"): night climb, the wall, the drop, dawn ridge, loop back. | Owner |
| Dec 1 | A/B, not replacing. Dec 1 posts untouched. | Owner |
| Dec 1 | Add hashtags to every caption (TikTok had none). | Owner |
| Dec 2 | Post Fri Dec 4, 7:00 AM CT ("Yes"). | Owner |
| Dec 2 | "all four but lets all try the trial reel": YouTube, Instagram as a Trial Reel, TikTok, Facebook. | Owner |
| Dec 3 | New Instagram first comment: "Which step are you on right now? Say it here. / Still on the stair? Follow and keep climbing. 💪" | Owner |
| Dec 4 | "open composers": Claude fills caption, hashtags and location in each composer; the owner adds the video and cover and presses Post. First comment within a minute of going live. | Owner |
| Dec 5 | Put every file, doc and this process in the hub so the main Claude can work from it. | Owner |

PRs: #268 (renderer, cuts, kit, QC) and #273 (all four platforms, IG Trial Reel, calendar), both merged by the owner.

## The concept

"Night climb to the wall to dawn", tied to the Shaolin Temple location tag and the FREQ gold:

- **0:00 to 1:32, the climb.** A brown-skinned man in a dark robe and gold sash climbs a zig-zag stone stair up a night mountain toward a temple with one lit window. Each sung "up" lights the next step gold; the last hits flare the temple.
- **1:32 to 1:46, the wall.** Inside, he sits facing a stone wall with one lantern (a nod to Bodhidharma's wall-gazing at Shaolin). The ups crack the wall with gold, a callback to the Dec 1 gold veins.
- **1:46.6, the silence.** The lantern goes out; one gold thread stays. Never full black.
- **1:47.1, the drop.** Hard cut on the beat: the wall bursts open in gold and he rises.
- **2:25 to 3:19, dawn ridge.** Gold settles into dawn: wide, close, then a pan across the peaks.
- **3:19 to 3:37, the loop.** Dusk, mist carries him back to the foot of the night stair. The last frame is the first frame.

## Look test (Dec 1)

Five stills plus a contact sheet, in [look_test/](look_test/):

| Still | Song time | Moment |
| --- | --- | --- |
| [1_0m12_climb.png](look_test/1_0m12_climb.png) | 0:12 | the night stair |
| [2_0m16_up.png](look_test/2_0m16_up.png) | 0:16 | a step lights on "up" |
| [3_1m40_the-wall.png](look_test/3_1m40_the-wall.png) | 1:40 | seated before the cracking wall |
| [4_1m48_break-through.png](look_test/4_1m48_break-through.png) | 1:48 | the drop, the wall breaks open |
| [5_2m45_the-ridge.png](look_test/5_2m45_the-ridge.png) | 2:45 | dawn ridge |
| [contact_sheet_look_test.jpg](look_test/contact_sheet_look_test.jpg) | | all five on one sheet |

Caption contrast was measured on the stills before the build: cream worst 4.9:1, gold worst 3.3:1.

## How it was built

**Why a custom renderer.** The usual animate engine and Remotion need a Chromium that this container didn't have, and downloads were blocked. So the picture is drawn by a small Python renderer (Pillow and NumPy only, nothing installed): [scripts/freq_cutpaper/](../../scripts/freq_cutpaper/).

| File | Job |
| --- | --- |
| `paper.py` | paper textures, torn edges, layered cut-paper look |
| `figure.py` | the climber, seated and rising poses |
| `scenes.py` | mountain, stair, temple, wall, ridge; step light levels, temple flare, crack glow and pulse, cave mouth width, sun height |
| `text.py` | type for the title card, corner tag and covers |
| `stills.py` | look-test stills |
| `timeline.py` | the shot list, transitions, song time to plate frame |
| `render.py` | renders a whole plate (vertical `v` or 16:9 `h`) on 4 cores, piped to ffmpeg |
| `preview.py` | contact sheets of chosen moments, for framing checks |
| `make_cuts.py` | cuts the five deliverables, burns captions, adds the corner tag, audio gain, reel loop dissolve |
| `covers.py` | covers from the drop frame with the NDCH mark |
| `qc_binaural.py` | checks both binaural carriers, one per ear, and the beat |
| `qc_contrast.py` | checks caption contrast against the pixels around the letters |

**Timing.** Driven by the track's own `freq/tracks/002_MASTER_MY_FOCUS/timing.json` (79 hooks, 16 "up" lines, silence 106.55 to 107.1 s, drop at 107.1 s) and `visual.json` sections.

**Shots.** flight 1 (0 to 36.3 s), flight 2 mirrored (to 72.2), flight 3 (to 89.9), wall (to 107.1, hard cut on the drop), drop (to 125.75), risen (to 145.4), ridge 1 to 3 (to 207.6), loop end. Transitions are 0.5 to 0.8 s mist drifts and light dissolves. No framing holds still longer than about 20 s.

**Audio.** The verified Lucid Commander binaural master from `scripts/freq-binaural.ts 002` on take A (3:37): all 10 of its checks ok. Carriers 349.228 Hz left and 363.728 Hz right, a 14.5 Hz beat.

**Plates.** Vertical 1080x1920 took 981 s; 16:9 1920x1080 took 1,994 s, both at 24 fps.

**Cuts.**

| Cut | What |
| --- | --- |
| youtube | 16:9, full song, title card 0 to 2.2 s |
| vertical | 9:16, full song |
| cut3m | 9:16, 2:59 starting 0:36.6, opens moving on the hook |
| short | 9:16, 58.8 s from 1:48.0 |
| hook | 9:16, 17.6 s, 1:48.0 to 2:05.6 |

Reels dissolve back into their own first frame so the platform loop is seamless. Captions are the exact sung words, retimed from the track's own `captions_full.ass` and `captions_youtube.ass`.

## The one real fix: caption halo

The first cuts read badly over the gold burst after the drop: the gold "up!" measured about 1.6:1 against the picture. Fix: a soft dark halo event under every sung line (`make_cuts.halo`). On the night scenes it disappears into the dark; on the gold it keeps the words readable. The corner tag and NDCH mark got the same halo. The title card also moved up to y=250, where it had sat over the figure. `qc_contrast.py` was rewritten to measure letters against a 5 to 16 px ring around them in the final frame, and all five cuts were re-cut and re-checked.

## QC (Dec 1, on the exact upload files)

All five pass: -14.1 LUFS, true peak -2.8 to -5.2 dBTP, beat 14.50 Hz in both ears across three windows, worst caption contrast 10.8:1 cream and 4.7:1 gold. The repo gate `scripts/freq-qc.ts 002` on the YouTube and 3-minute files: READY after review. Its one warning is about the Dec 1 post's own vertical cover, not this one. Full table: [QC_FREQ_002_VISUAL.md](QC_FREQ_002_VISUAL.md).

Still by hand before posting: one full watch with sound, the one-earbud test, the covers at thumbnail size.

## Posting plan and posting day

Everything platform-side is in [POST_KIT.json](POST_KIT.json): titles, captions, hashtags (#NDCH #NDCHFREQ #Affirmations #Focus #MasterMyFocus; Facebook #NDCH #NDCHFREQ #Focus), Shaolin Temple location, alt text, first comments, and the test plan.

| Platform | File | Notes |
| --- | --- | --- |
| YouTube | youtube.mp4 + cover_horizontal.jpg | NDCH channel (Studio may open on NDCH Luxury: switch) |
| Instagram | cut3m.mp4 + cover_vertical.jpg | as a Trial Reel; the Trial toggle shows only after the video is added |
| TikTok | cut3m.mp4 + cover_vertical.jpg | 7:05 AM |
| Facebook | cut3m.mp4 + cover_vertical.jpg | reel |

Fri Dec 4, after the owner said "open composers" (10:43 AM CT):

- Live check first: nothing for 002 VISUAL was up on any of the four; the Dec 1 posts were untouched.
- Meta Business Suite reel composer: Facebook and Instagram both selected, captions set per platform, Shaolin Temple (Dengfeng, Henan) tagged.
- YouTube Studio upload (NDCH channel) and TikTok upload pages opened. Both show the text fields only after a video is picked, so they wait on the owner's upload, then the title, description and caption get filled.
- Claude never posts or schedules. The owner adds the video and cover and presses Post; the first comment goes up within a minute.

Whether each post went live is not recorded here. Check each platform before reading the test.

## Reading the A/B test

Read 7 days after each post, against FREQ 002 | MASTER MY FOCUS (gold-vein visualizer, Tue Dec 1, 7:00 AM CT): views per follower, average watch time and % viewed, shares and saves, replays on reels. Instagram's Trial Reel goes to non-followers first, so compare its reach and watch time with that in mind.

## Where the files are

- **On main, this folder:** README, POST_KIT.json, QC, this file, both covers, the look-test stills, and the short and hook cuts in [cuts/](cuts/).
- **Too big to commit (over 50 MB):** the youtube (91.0 MB), vertical (82.0 MB) and cut3m (71.6 MB) cuts. They belong on a GitHub release tagged `freq-002-visual`. See the README for where they are now.
- **Claude Duet project files:** all five cuts, both covers and the stills at `freq/002_master_my_focus_visual/`. Those copies carry a C2PA "Claude provided this file" box; the audio and video streams are identical.

## SHA-256

```
aed2f32e9a02f62a5d55ce9ff27b0144f4e285efea3154760b89301050fb6e53  FREQ_002_MASTER_MY_FOCUS_VISUAL_youtube.mp4
c816bd5d4a617fe4c62b8aa321f320cdbee94169cbc202be0332d436256b021a  FREQ_002_MASTER_MY_FOCUS_VISUAL_vertical.mp4
de2dc66f39aa5d238cfddc5362249b7dbb4fdb1f819b7d00817b531e33f6cb60  FREQ_002_MASTER_MY_FOCUS_VISUAL_cut3m.mp4
7527104256d5f7606c603a69a5dc437b6e7e37f40ed1c4be940208299860d357  FREQ_002_MASTER_MY_FOCUS_VISUAL_short.mp4
07dfd70728fc7dbb8e4034e54da1a92943dee82796aed68f3aae0322bcf40da2  FREQ_002_MASTER_MY_FOCUS_VISUAL_hook.mp4
```

These are the project-files copies (with the C2PA box), which are the ones the owner has.

## Lessons for the next FREQ

- Measure caption contrast on the final frame, not the plate, and plan a halo under captions whenever the picture turns bright.
- YouTube Studio and TikTok show text fields only after a video is picked; Meta shows the Trial Reel toggle only after a video is added. "Open composers" can fill Meta fully, but YouTube and TikTok wait for the owner's upload.
- The 16:9 plate takes about twice as long as the vertical one; start it first.
- FREQ engine v2 (3D seeker, audio-reactive) was approved Dec 2; 001 and 002 are to be rebuilt in it later. This cut-paper build is the reference for what the A/B shows.
