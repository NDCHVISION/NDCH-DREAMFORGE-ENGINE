# REALMS 001 Abundance: AI shot map

Look: "Hand-Kept Dawn" (research in the project folder, realms/_reference/001_abundance/RESEARCH.md).
Stills: `REALMS_001_REF.json` first (character and glasshouse references, saved to `refs/keeper.png` and `refs/house.png` once picked), then `REALMS_001_A.json` (16 shots that reference them).
Clips: gen4_turbo image-to-video, 720:1280, 10 s, one camera move per clip in CAMERA.md wording, upscaled to 1080 in the edit.

| Clip | Song time (s) | Section and line | Shot | Camera |
| ---: | --- | --- | --- | --- |
| 1 | 0.14-17.41 | intro, "Light on the glass" 8.65 | rain on wavy glass | slow rack focus, locked |
| 2 | 17.41-31.42 | intro | exterior pre-dawn | slow push in |
| 3 | 31.42-36 | verse 1, "door unlatched" 32.09 | hand lifts the latch | locked close-up |
| 4 | 36-41.4 | verse 1, seeds 35.99 | steps in through sun bars | slow follow |
| 5 | 41.4-61.7 | verse 1, maps and ledger 41.38 | bench top-down | slow truck right |
| 6 | 61.7-73.9 | "Every window is a question" 61.68 | looks up at the roof | slow tilt up |
| 7 | 73.9-88.6 | chorus 1, 72.59 | east doors open, gold floods | slow pull back |
| 8 | 88.6-101 | chorus 1 | backlit leaves, pollen | slow orbit |
| 9 | 101-115.2 | "I keep the books and I ring the bell" 88.68 | writes in the ledger | locked (the one held shot) |
| 10 | 115.2-148.5 | verse 2 | presses a seed | slow push in |
| 11 | 148.5-163.2 | chorus 2, bell 161.75 | rings the bell, birds lift | slow low arc |
| 12 | 163.2-180.6 | chorus 2 | waters the seedlings | slow truck left |
| 13 | 180.6-210.1 | bridge, "Quiet now" 191.27 | tea by the window | very slow push in |
| 14 | 210.1-222.3 | "Open the door." 216.95 | walks to the door, reaches | slow follow |
| 15 | 222.3-253.2 | final chorus (hook 220.18-236.20) | walks the aisle in full light | slow pull back, then rise |
| 16 | 253.2-298.3 | outro, "Seeds in my hands" 257.33 | seeds in palms, door open outward | slow push in, fade to loop on clip 1 |

Long sections reuse a clip with a speed ramp, a mirrored second take, or the second still variant; cuts land on downbeats from `mv/songmap.json`. Captions and the NDCH mark are added in the edit, never generated.

## Generated clips in the repo

`clips/` holds the Runway clips that are made, named `REALMS_001_A_clipNN.mp4` (720×1280, 24 fps, H.264). So far: clip 07 (east doors open, gold floods) and clip 15 (walks the aisle in full light), each 5 s from `REALMS_001_A_clips.json`. Upscale to 1080 in the edit.

## Stills in the repo

`stills/REALMS_001_A_still_clipNN_v1.png` and `_v2.png` are the two still variants for each clip (1088×1920 PNG), the image-to-video sources and the "second still variant" used for long sections. Variants are in for clips 01–06 and 08–16 (clip 01's two are 1080×1920); clips 07 and 15 use the `.jpg` stills already here.

## Picks for the clips run (Dec 4)

Stills used as clip first frames: 03 v2, 04 v1, 05 v2 (v1 has lettering in the ledger), 06 v1, 08 v1, 11 v2, 13 v1, 14 v1, 16 v1 (v2 crops her face). Clip 07 reuses `REALMS_001_A_clip07.jpg` with a new motion prompt (the door stays open and she stays inside facing us; the first take swung the door shut with her behind the glass). Clip 15 stays the 5 s take already in `clips/`.

Clips 09, 10 and 12 are rerolled as stills first: both takes of each came back on a plain painted backdrop because their prompts had no glasshouse reference. Their prompts now place them inside `@house`, and clip 09's ledger holds drawings only. Clips 01 and 02 now have their stills (`still_clip01_v1/v2`, `still_clip02_v1/v2`).

Clips 03 and 04 are 5 s (their song sections are 4.6 s and 5.4 s); the rest are 10 s.
