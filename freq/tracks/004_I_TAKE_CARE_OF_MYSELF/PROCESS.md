# FREQ 004 "I Take Care of Myself": how the video was made

## Dec 5 rebuild: anime, code only (current)

The owner rejected the engine-v2 raymarch render below, which had a dancing figure. FREQ 004 was rebuilt as three.js anime worlds and rendered in a headless browser.

- **The figure:** a faceless ink silhouette with a gold rim light. He never dances; he walks, runs, trains, swims and stands.
- **The edit:** it follows the song's measured energy, not the lyric blocks.
  - Groove passages: street, gym, ridge and lake.
  - Bass-out breakdowns: underwater, the night lake and the near-silence hold.
  - The drops: the psychedelic underwater and ridge passages, the street sprint and a cross-world montage.
  - It ends on a dawn rooftop, and the last 2.75 s walk into frame 1 so the video loops.
- **Code and how to re-render:** `freq/circuit/freq004/README.md`.
- **Audio:** the Core Reboot binaural mix from `npm run freq:binaural`, verified.
- **Captions:** the `captions_*.ass` files in this folder.
- **Mark:** the NDCH flat mark in the corner.
- **Cuts:** the five cuts come from `finish.py` there, at 24 fps.
- **Gate:** see `qc/` for the result.

---

## Earlier: engine-v2 (rejected Dec 5)

Status (Dec 5, 2026): rendered and QC'd, not posted, nothing scheduled. Release is planned for Fri Dec 11, 7:00 AM CT.
The user has said the video looks weak ("low key ass") and has not yet said what is off, so the look is open for critique.

Where things are:

- **Videos and covers:** meant for a draft GitHub release `freq-004` on this repo (collaborators only until published). Release creation was refused from the session that made this, so the release may not exist yet; the files are also in the project's `freq/004_take_care/final/` folder in Claude Duet.
  - Five cuts: youtube, vertical, cut3m, short, hook.
  - Two covers.
  - A 720p review copy.
- **Captions, timing and covers:** this folder (`captions_*.ass`, `prep/`, `covers/`, `qc/`).
- **Engine code that rendered it:** `engine-v2/freq004/`. Its README says how to re-render.

## 1. Inputs

- Song: Suno take ce3b7230, 3:45 (225.6 s), Afrobeats-techno, 124.6 BPM.
  - Master: `songs/` (FLAC).
  - Release audio: the Core Reboot binaural mix from `npm run freq:binaural`, B3 246.942 / 254.772 Hz (`FREQ_004_..._binaural.report.json`).
- Lyrics: pasted by the user on Dec 2 (`lyrics.txt`), 200 sung lines. Most lines are the hook "I look after myself".
- Brand rules applied:
  - The figure is a brown-skinned man.
  - Captions match the sung lyrics word for word.
  - Reels open on the sung hook at frame 1 and loop their last frame into the first.
  - Video is H.264 1080p at 10 Mbps or more; audio is -14 ±1 LUFS with true peak at or below -1 dBTP.
  - NDCH mark on every cover.

## 2. Engine and look (Dec 2–3)

FREQ 001–003 were cut-paper animations. On Dec 2 the user asked for a ceiling test of a real 3D engine, then approved
"Engine V2" for FREQ 004 onward ("we will rebuild 001 and 002 in it later too").

**Engine:** GLSL raymarching on the CPU, using Mesa llvmpipe and moderngl under xvfb.
- Stone tunnel and light shaft, with a volumetric beam.
- About 1,100 3D embers.
- Adaptive motion blur, up to 10 subframes on fast frames.
- Depth of field, bloom, an ACES grade and a "punch" S-curve.

**Figure:** a hooded man on a procedural skeleton.

Rounds of feedback from the user, in order:

1. "Fix the figure, play with camera direction, movement of the figure is key." Added a rig, a one-take camera and a hem spring.
2. "More aesthetic face, hair with waves." Built a new head and crown waves.
3. A reference photo, used for style only. Added:
   - a square line-up and a full groomed beard;
   - heavier lids, full lips and a broad jaw;
   - deep brown skin, a stud and a thin gold chain;
   - a coat with twill, a placket and buttons;
   - detailed stone and floor.
   The user approved this round ("Ok perfect produce") and it was locked.
4. Dec 3 rework, from the user's notes on the dance and motion check:
   - Hair is now a shell clipped to the hairline, with a low nape.
   - Softer brows.
   - The hood-down drape is redone.
   - Eyes: the iris was 62% of the opening, which looked doll-like, and is now about 40%, the real proportion. The sclera is greyer.
   - Skin shading follows dark-skin rendering practice (sheen, not flat diffuse).
   - Neck and coat shoulders fixed.
   - Moss in the floor joints.
   - The camera is calmer: orbit speeds ×0.4, short blends became clean cuts, kick shake removed.
   - A masculine groove: wide low base, sit-down hit on the beat, short pumps.
   The user said "Start the render" on these stills and the v3 motion check.

`engine-v2/freq004/shaders/scene2.frag` is this Dec 3 version.

## 3. Song clock (Dec 2)

- `songprep.py` and `lyralign.py` build the beat grid, 17 sections, audio envelopes and the timing of every lyric line. 98% of words landed on voice.
  - The repo's own `scripts/songmap` needs Demucs and WhisperX weights, which could not be fetched here.
- `chor004.py` blocks the dance over the whole song. `cam004.py` keys the shots.
  - Walk in, embrace, hood, look up.
  - Groove on the beat, with gestures on the tag lines.
  - Kneel, 68.8–84 s.
  - Stairs appear one per line from 109.8 s.
  - Climb one stair per beat, 127.5–136.7 s.
  - Whiteout, 161.2 s.
  - Breath ritual, 176.6 s.
  - Crane finale, 207.5 s, ending back where he started.
- Reel windows are whole bars, so the loops land:
  - cut3m: 50.6 s + 90 bars (173.3 s).
  - short: 127.4 s + 30 bars (57.8 s).
  - hook: 127.4 s + 10 bars (19.3 s).
  - All three open on "I look after myself".

## 4. Render (Dec 3–4)

- Two picture masters were rendered natively: 9:16 at 1080×1920 and 16:9 at 1920×1080. 6,768 frames each, scale 0.9, CRF 14 intermediates.
- The first launch on Dec 3 produced nothing.
  - A loop-variable bug in the driver.
  - The container also killed detached workers once the session went idle.
- Relaunched Dec 4 01:39 UTC with `run_plates2.sh`.
  - 10-frame chunks, 2 workers.
  - Each chunk mirrored to project storage.
  - Timeboxed in 2-hour blocks and relaunched 10 times.
- Done Dec 4 19:46 UTC, about 18 h of CPU render for both masters.

## 5. Finishing and QC (Dec 4–5)

`finish004.py` makes five cuts from the two masters.
- Captions are burned in.
- Audio is the binaural mix: trimmed, de-clicked, with plain gain per cut and no limiter.
- Reels dissolve their last frame into the first.

Problems QC found and fixed:

- **Reel loudness:** the first encode had reels at -12.7, -12.1 and -11.8 LUFS. Fixed with fixed gain per cut. All cuts now sit at -14.0 (short -13.9), with true peak -2.4 to -4.5 dBTP.
- **Dropped captions:** four quick repeats of "I look after myself" (under 0.6 s each) had no caption. They are now held on screen.
- **Clipped end-card title:** the vertical end card clipped "I TAKE CARE OF MYSELF" at both edges, so it now wraps to two lines.
- **59 s short opening:** its caption faded in after frame 1. It now opens with the words on screen.

**Covers:** an engine still at 140 s (arms up in the rings), the title and the NDCH mark, at 1080×1920 and 1920×1080 (`covers/`).

**Smaller files (Dec 5):** project storage was full, so the user said yes to replacing the cuts with 12 Mbps re-encodes.
- Same masters and graph; CRF 17 with maxrate 12M.
- The audio stream is copied byte for byte from the QC'd files.
- Results:
  - youtube 469 → 348 MB;
  - vertical 469 → 347 MB;
  - cut3m 442 → 268 MB;
  - short 148 → 90 MB;
  - hook 50 → 30 MB;
  - loudness unchanged (-14.0, short -13.9), true peak -2.4 to -4.5, loop seams 2.0–2.4 of 255;
  - each is 12.0 Mbps, with the same frame count and duration;
  - SSIM 0.98 against the QC'd files (measured after a light blur, because film grain makes raw SSIM read low).
- The full table is in `qc/QC_12mbps.md`.

**Hub gate (`node scripts/freq-qc.ts 004 ...`), Dec 5:** on the 12 Mbps files it reads NOT READY with 1 failing and 1 to review (`qc/QC_FREQ_004.md`). Every video check passes.
- The full-captions check flagged 24 lyric words as missing.
  - **16 words, fixed:** the held quick repeats were each a single cue, so the check counted one line where two were sung. Now every sung repeat has its own cue, and the cues join with no fade, so the captions render the same frames as before (checked frame by frame), and the videos did not need a re-render.
  - **8 words, open:** see below.
- The covers warning reads the older covers in `assets/covers/`, which are 941×1670. The post kit points there, not at `covers/` in this folder.

## 6. Known weak spots and open questions

- **The user's verdict:** "low key ass". What is off has not been said yet. Candidates worth a look:
  - the face still reads as stylized or procedural CG rather than a real person;
  - the set is one stone tunnel and shaft for 3:45;
  - the dance repeats its groove patterns;
  - the grade is dark;
  - the CPU render budget capped detail (scale 0.9, at most 10 blur subframes).
- **Outro under the end card:** the last 3 s show the end title over "Self first. All good. I look after myself." In full, youtube and cut3m these 8 words, 4 of them in cut3m, have no caption, so the gate still fails on them.
  - In FREQ 001 and 002 the song ended before the card, so this didn't come up.
  - The fix is a layout choice for the user: shorten or move the card, or caption the outro above it.
- **Two cover sets:**
  - The post kit (`posts/freq/004_...json`) points at older covers in `assets/covers/`.
  - The engine covers are in `covers/` here.
  - Pick one before release.
- **Hands and coat:** hands are simple and the coat hides the legs from behind.
- **FREQ 001 never got an engine video:** FREQ 001's song file was not reachable when the engine was tested.

## 7. Files in this folder

- `lyrics.txt`: the lyric sheet. `songs/`: the master and the lyric sheet as written.
- `captions_full.ass` (vertical full), `captions_youtube.ass`, `captions_short.ass` (cut3m), `captions_short59.ass` (short), `captions_hook.ass`.
- `prep/songmap.json` (line and word timing, sections), `prep/env.json` (audio envelopes), `prep/timeline.png`.
- `covers/FREQ_004_cover_vertical.jpg`, `covers/FREQ_004_cover_youtube.jpg`.
- `qc/`: gate report and the 12 Mbps QC table.
