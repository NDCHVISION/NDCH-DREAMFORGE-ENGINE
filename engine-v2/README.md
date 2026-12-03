# Engine V2 (the standard engine, issue #279)

A real-time-style 3D music-video engine: Python + moderngl + GLSL, rendered headless on the CPU (Mesa llvmpipe).
Each frame raymarches a stone tunnel and light shaft, a hooded figure on a procedural skeleton (`rig.py`), a spiral stair
of light and embers, then motion blur (subframes), depth of field, bloom and an ACES grade (`shaders/post.glsl`).
The act ("ascent": walk into the light, arrive, look up, climb one stair per hit, arms wide) is 17.77 s on its own clock;
`episode.py` warps it onto any window of a song so the cuts and the climb land on the music.

V1 (the Remotion pipeline in `remotion/`) still works and stays behind a flag until REALMS 001 and 002 are out on V2:
`bash engine-v2/render.sh <NNN_NAME> --engine v1`.

## Set up

```
python3 -m pip install -r engine-v2/requirements.txt     # pinned: moderngl, numpy, pillow, scipy, pocketsphinx
# system: ffmpeg 6.1+ with libx264 and libass, xvfb (xvfb-run), Mesa (llvmpipe gives GL 4.5)
```

No binary assets to fetch: shaders are in `shaders/`, fonts in `assets/fonts/`, the mark in `assets/brand/flat/`.
Envelopes, songmaps and episodes are generated from the master (below); they live in `renders/` (not in git).

## One command per REALMS release, or per cut

```
bash engine-v2/render.sh 001_ABUNDANCE            # prep, both picture masters, all five cuts, QC
bash engine-v2/render.sh 001_ABUNDANCE youtube    # 16:9 full song
bash engine-v2/render.sh 001_ABUNDANCE vertical   # 9:16 full song
bash engine-v2/render.sh 001_ABUNDANCE cut3m      # Reels/TikTok/Facebook cut (window from DUET_ORDERS.md)
bash engine-v2/render.sh 001_ABUNDANCE short      # 59 s Short (window from DUET_ORDERS.md)
bash engine-v2/render.sh 001_ABUNDANCE hook       # 16 s hook, loops seamlessly on the bar line
npm run realms:render -- 001_ABUNDANCE            # the same, through npm
```

Before the first run, make the binaural release mix and put it in `renders/realms_v2/<NNN>/` under the release name
(`realms_v2.py` names it): `node --experimental-strip-types scripts/freq-binaural.ts --protocol DreamForge <master.flac> --out <dir>`
(or `npm run freq:binaural -- …` with node_modules installed).

Each full-song master is resumable 300-frame chunks (`chunkrender.py`); a stopped run picks up where it left off.
`WORKERS=2` (default) runs two render processes; on 4 CPUs a frame takes about 5 to 10 s, so one full-song master
(about 8,950 frames) is about 15 to 20 hours. The cut3m, Short and hook are cut from the vertical master.

Per step: `npm run v2:prep -- 001_ABUNDANCE`, `npm run v2:finish -- 001_ABUNDANCE <role>`, `npm run v2:qc -- 001_ABUNDANCE`.
QC writes `qc_v2.json`: size, SHA-256, video Mbps (>= 10), LUFS (-14 +-1), true peak (<= -1 dBTP), yuv420p TV BT.709.

## What the REALMS layout does (`realms/realms_v2.py`)

- Songmap and envelopes from `songprep/songprep.py`; caption timing from the checked word timing in `mv/song.json`.
- One ascent per 8 bars, cut on the downbeat; the first starts on frame 0 so the hook is there from frame one.
- Captions (`songprep/linecaptions.py --series REALMS`): Cormorant Garamond with a shadow, "NDCH REALMS · 001" header,
  an opening title card (NDCH REALMS · 001 / ABUNDANCE / THIS IS ABUNDANCE) and the end card.
- Cream flat NDCH mark, 80 px at 80 % opacity, top right. Audio: the binaural mix with `realm.json` release.gainDb.
- Encode: H.264 High, CRF 17 capped at 24 Mbps, yuv420p TV range BT.709, AAC 320k 48 kHz, faststart.

## Face and figure rules (issue #279 step 2)

- `DFE_FACE=hooded` (the default): the hood stays up for the whole act and everything on the head inside it is held in
  shadow (`faceShade` in `shaders/scene2.frag`); the two face shots (hook 5 and 6) are back-lit wides from behind.
  No lit face anywhere until the head is rebuilt. `DFE_FACE=open` brings back the hood-down reveal for look-dev only.
- One protagonist: the engine draws a single figure.

## Other switches

- `DFE_LOOK=v3` (default): smooth charcoal cloth, a gold edge light that keeps the figure's silhouette readable at phone size,
  cool fill in the shadows, deeper teal-and-gold grade. `DFE_LOOK=v2` gives the look before the #279 quality review.

- `DFE_ASPECT=16:9` renders 1920x1080 (same camera and fovY), default 9:16 at 1080x1920.
- `DFE_ENV=<env.json>` picks the envelopes for a bare act render (`python engine2.py frames <dir> 2.0,9.0 1.0 3`).
- `PORTRAIT=az,el,dist,fov` look-dev camera around the head.

## FREQ

`songprep/songprep.py MASTER OUT --lyrics lyrics.txt` (forced alignment with `lyralign.py`; slow on long songs),
then `linecaptions.py` (FREQ style by default) and `chunkrender.py --episode`, `finish_episode.py` as in the yt-freq
channel's runs. Look variants that stayed in that channel and are not here: `scene2_LOCKED_freq004.frag`,
`scene2_lineup_detail.frag`, `scene2_facewaves.frag`.
