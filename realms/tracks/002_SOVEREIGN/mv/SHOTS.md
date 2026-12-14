# REALMS 002 · SOVEREIGN "I Am Sovereign": the calm night

Rebuild of 002 (the v2 render was rejected 2026-12-12). The 002B world (the lighthouse on the headland), told as the
calm night before 002B's storm, in the **photoreal** CIRCUIT engine of 001 and 003 (owner, Dec 13: "change the
character and increase the quality with our newer tools").

- Scene source: `freq/circuit/realms_002.src.html`; `run/build_scene.py` builds `realms_002.html` from it. The first
  cut was generated from 002B by `run/from_002B.py` (kept for the record, no longer run).
- Look: physically based materials (limewashed tower, granite, black-painted iron, brass, oak), image-based light from
  the night sky, moonlight as the key with soft shadows, ambient occlusion, depth of field on him, filmic night grade.
  Sky: real starfield and Milky Way, a bright moon low behind the headland (seen from the sea), moonlit cloud. Sea:
  Fresnel reflection of the sky, the moon's glitter path, the lamp's beams on the water, surf on the rocks.
- The keeper: the same man as 001 and 003 (Mixamo Alex, Caesar cut with a low fade and 360 waves), in an oxblood wool
  coat with long sleeves, charcoal trousers, brown boots (`run/keeper2_look.py`, from 003's `keeper3_look.py`).
  He faces the way he walks (the cel build had him turned round with the keeper rig). Winding the clockwork uses his
  rope-pull move; the clockwork case is waist high.
- Audio master: `run/master_audio.sh` (Core Reboot 7.83 Hz, -14.0 LUFS, peak -1.6 dBFS).
- Song: `songs/sovereign_e645755b_5m23.flac` (323.2 s). Sections: `sections.json`. Beats: `beats.json` (light librosa
  half-time map, ~68 BPM, downbeats fitted to sung line starts, mean error 0.63 s; not a full songmap).
- Release: Wed Dec 23 7:00 AM CT (Short 12 PM same day, cut3m Thu Dec 31, hook Thu Jan 7). See `posts/realms/002_SOVEREIGN.json`.

## Story beats

| Song | Time | Keeper | Weather / light |
| --- | --- | --- | --- |
| Intro | 0:00-0:21 | not yet in frame: in from the sea to the dark tower | calm, moon, lamp dark |
| Verse 1 | 0:21-0:58 | walks the cliff path with his hand lantern | calm |
| Pre-chorus | 0:58-1:15 | door, then up the spiral stair ("Breathe in, slow") | |
| Chorus 1 | 1:15-1:43 | rises through the hatch; **the lamp catches at 1:16** ("Hold the lamp and let it burn"); out on the gallery | first beams cross the headland |
| Verse 2 | 1:49-2:29 | back in, winds the clockwork, watches from the window | a squall builds (rain, no lightning) |
| Pre-chorus 2 | 2:31-2:43 | out through the gallery door ("Choose once more") | squall clearing |
| Chorus 2 | 2:45-3:13 | on the gallery as the ship passes safely in the beam | clear, moon back |
| Bridge | 3:14-3:54 | inside by the lens, still | |
| Build | 3:55-4:06 | walks round the lens | |
| Final chorus | 4:06-4:41 | out to the gallery; the lamp lifts; crane to the moon; ship rounds the point | flare |
| Outro | 4:44-end | wide on the whole headland, the light turning | |

He walks, climbs, winds and stands watch: no dancing, no soft poses.

## Cut

31 shots on the measured sections; transitions are fade, cont, wipe, flash, dip and flare (no lightning-strike cuts
on the calm night). The full list with times is the `SHOTS` array in the scene.

## Status

- [x] Scene built from 002B, retimed to 002, calm-night weather, ship path, lamp ignition, 31 shots
- [x] Converted to photoreal; the keeper in his 002 wardrobe
- [x] `qc_circuit.mjs realms_002.html` PASS (Q1 to Q6) with the keeper rig
- [x] Audio master
- [x] Review stills sent to the owner (Dec 14)
- [x] PC render (`RUN_RENDER.bat`, job 002, ss=2): Dec 14, 7.0 h, 7,752 frames, 62 Mbps master
- [x] Release checks on the master: -14.0 LUFS, peak -1.7 dBFS, 1080x1920 24 fps, 323.04 s. Two defects found by
      blackdetect and fixed in the scene: 0.5 s of black at 1:14.6 (the stair's last turn goes dark under the floor:
      the hatch shot now cuts in at 1:14.3) and 0.4 s at 4:07.3 (the final-chorus crane passed behind the lantern:
      redesigned, up at him on the gallery then up and out). Redrawn with `PATCH_002.bat` (patch mode in render_pc)
      and spliced, not a full re-render. Done Dec 14: frame counts match, splices seamless, blackdetect clean (only the
      opening fade and the planned dip at 2:25.5).
- [x] Cuts (`run/cuts.sh`): _vertical_youtube 16.2 Mbps -14.0 LUFS; _short 53.2 s -13.1; _cut3m 171.9 s -13.6; _hook 28.7 s -13.0; all peaks <= -1.6 dBFS
- [x] Covers in the REALMS template from the render (`run/covers.mjs`): assets/covers/REALMS_002_SOVEREIGN_photoreal_{vertical,horizontal}.jpg
- [ ] Gemini review (rule 36), then schedule Wed Dec 23
