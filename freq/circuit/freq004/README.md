# FREQ 004 "I Take Care of Myself": anime render (THE CIRCUIT, code only)

This folder rebuilds FREQ 004 as anime-style three.js worlds. The figure is a faceless ink silhouette (Mixamo "David") with a gold rim light, and each world is drawn in code. Each world page draws one frame on request, at any song time. `render.mjs` drives the pages in headless Chrome and writes one JPEG per 24 fps song frame into a single `final/` folder.

It replaces the engine-v2 raymarch version, which the owner rejected on Dec 5.

## Worlds, mapped to the song's real energy

The section times come from `prep/songmap.json` downbeats and the bass envelope.

| Song time | Page | Section | What happens |
| --- | --- | --- | --- |
| 0–22.57 | `chunk1.html` | intro / build | He walks a rain-wet night street. The page is retimed to the song with TMAP. |
| 22.57–39.67 | `chunk2.html` | groove | Gym: walk in, guard, heavy bag, an impact frame. |
| 39.67–50.71 | `chunk3.html` | 808 pocket | Dawn ridge run. The camera punches on the kick. |
| 50.71–68.79 | `lake.html?mode=arrive` | groove | He runs down to a mirror lake, stands at the edge, and wades in toward the sun. |
| 68.79–84.19 | `under.html?mode=under1` | breakdown (bass out) | He plunges in and drifts through light shafts. Rings, warp and light build to the drop. |
| 84.19–99.60 | `under.html?mode=drop1` | drop 1 | Psychedelic drop: kaleidoscope, beat rings, a palette turn every two bars. He ends swimming up to the light. |
| 99.60–107.30 | `lake.html?mode=surface` | breakdown | He breaks the surface at sunrise and walks out. |
| 107.30–130.41 | `home.html?mode=home` | stutter | Blue-hour rooftop. Push-ups and shadowboxing play on the bars with bass; close stillness plays on the bars without it. He ends at the edge looking down. |
| 130.41–145.82 | `chunk1.html?mode=sprint&fx=0.7` | drop 2 | Street sprint, cut every bar. |
| 145.82–161.23 | `chunk2.html?tint=…` | breakdown + stutter | Gym again, ember-lit. |
| 161.23–176.63 | `chunk3.html?env=env_drop3.json&fx=0.75` | drop 3 | Psychedelic ridge run. |
| 176.63–192.04 | `lake.html?mode=night` | breakdown + near-silence | Night lake with stars and a moon path. The world holds its breath at 190.1. |
| 192.04–203.59 | `under.html?mode=drop4` | drop 4 | The biggest underwater psychedelia. |
| 203.59–207.45 | `under.html?mode=hold` | near-silence | He floats still and everything slows. |
| 207.45–215.15 | montage | drop 5 (peak) | A cut every half bar across every world, with impact frames. |
| 215.15–222.85 | `home.html?mode=outro` | outro | Dawn rooftop, calm. |
| 222.85–225.60 | `chunk1.html` (local −2.75–0) | tail | The walk that leads into frame 1, so the video loops. |

`fx.js` is the shared beat layer. It reads `env_song.json` and gives every page the same reactions on the real beats:

- **`punch`:** camera kick and bloom swell on the 808.
- **`fx`:** warp, palette cycling, chromatic split, speed lines and downbeat impact frames.
- **`tint` and `expo`:** variants of a page's colour and exposure.

## Rebuild

1. **Set up.**
   - Clone three.js r170 into `node_modules`.
   - Point a `glb/` link at the David moves. They are in the yt-freq channel's files, under `freq/mixamo/`.
   - Get `Xbot.glb` from the three.js examples.
   - The Mixamo files never go in this repo.
2. **Envelopes.** Run `npm run freq:binaural -- 004 <song.flac> --out renders/freq` and copy the output to `master.wav`. Then run `python3 mkenv.py <name> T0 T1` for each `env_*.json` (`song` = 0 to 225.6).
3. **Frames.** Run `./render_all.sh`. It renders about 5,400 frames at about 0.7 s each on 2 cores. Run `./render_b.sh` at the same time to work from the end; both skip frames that already exist.
4. **Plates.** Run `./plates.sh`. It adds the NDCH flat mark: gold on dark passages, cream on bright ones, at 80% opacity, top right. The 16:9 plate sets the vertical picture over a blurred copy of itself.
5. **Cuts.** Run `python3 finish.py --v plate_v.mp4 --h plate_h.mp4 --audio master.wav --caps freq/tracks/004_I_TAKE_CARE_OF_MYSELF --out cuts`. It is `engine-v2/freq004/finish004_12m.py` at 24 fps, and makes youtube, vertical, cut3m, short and hook.
6. **Gate.** Run `npm run freq:qc -- 004 --full cuts/…_vertical.mp4 --short cuts/…_short.mp4 --cut3m … --hook …`.
