# FREQ 004 engine snapshot ("I Take Care of Myself")

The exact code that rendered FREQ 004, frozen so the episode can be re-rendered or critiqued. It is a fork of the
Engine V2 files one folder up: same raymarched tunnel, figure and post chain, plus a song-clock choreography,
camera and finishing layer written for this track. The shared Engine V2 files were not changed; where a file here
also exists in `engine-v2/` (engine2, rig, episode, chunkrender, shaders) this copy is the one FREQ 004 used.

The story of how it was made, the decisions and the known weak spots are in
`freq/tracks/004_I_TAKE_CARE_OF_MYSELF/PROCESS.md`.

## Files

| File | What it does |
| --- | --- |
| `shaders/scene2.frag` | The look: tunnel, shaft, hooded figure, face, coat, stairs, embers. This is the Dec 3 rework the user approved, not the Dec 2 lock. |
| `shaders/post.glsl`, `shaders/scene.frag` | Bloom, DOF, ACES grade, punch curve; v1 scene kept for engine.py imports. |
| `engine.py`, `engine2.py` | Base renderer and the v2 one-take camera, hem spring and adaptive motion blur. |
| `engine3.py` | FREQ 004 layer: reads the song envelopes (`prep/env.json`), drives flashes, beam and rings from the choreography. `F004_ASPECT=v` renders 1080×1920, `F004_ASPECT=h` renders 1920×1080. |
| `rig.py`, `body004.py` | Skeleton and pose solver. |
| `chor004.py` | The dance on the song clock: walk in, embrace, hood, look up, groove on the beat, kneel (68.8–84 s), stairs one per line from 109.8 s, rig climb 127.5–136.7 s, whiteout 161.2 s, breath ritual 176.6 s, crane finale 207.5 s. Reads `prep/songmap.json`. |
| `cam004.py` | Keyed shot list on the song clock. |
| `chunkrender.py` | Resumable chunk renderer (10-frame chunks, 2 workers). |
| `run_plates2.sh` | Driver that renders both picture masters ("plates") chunk by chunk and concatenates them. |
| `finish004.py` | Five cuts from the plates: crop/trim, captions burned, binaural audio trimmed and leveled, reels dissolve their last frame into the first. |
| `finish004_12m.py` | Same, with the bitrate capped at 12 Mbps (the files in the release). |
| `covers004.py` | Covers from an engine still, title and NDCH mark. |
| `songprep.py`, `lyralign.py` | Beat grid, sections, envelopes and line timing from the master and lyric sheet. |
| `linecaptions.py` | FREQ-style captions from the songmap, checked word for word against the lyric sheet. |
| `env.json` | Old FREQ 002 envelopes that `engine.py` loads at import; `engine3.py` replaces them with FREQ 004's. |

## Re-render

```
python3 -m pip install -r engine-v2/requirements.txt      # pinned versions, Python 3.13
# system: ffmpeg 6.1+ (libx264, libass), xvfb-run, Mesa llvmpipe

cd engine-v2/freq004
# 1. picture masters (CPU only; about 8.5 h per aspect on 4 cores, 2 workers)
PY=python3 bash run_plates2.sh 6900      # rerun until it prints ALLDONE; output in renders/freq004/plate_{v,h}
# 2. cuts (binaural master from `npm run freq:binaural`)
python3 finish004_12m.py --v ../../renders/freq004/plate_v/plate_v.mp4 --h ../../renders/freq004/plate_h/plate_h.mp4 \
  --audio <FREQ_004_..._binaural.wav> --caps ../../freq/tracks/004_I_TAKE_CARE_OF_MYSELF --out ../../renders/freq004/cuts
# 3. gate
cd ../.. && node scripts/freq-qc.ts 004 --full renders/freq004/cuts/..._vertical.mp4 --short ..._short.mp4 \
  --cut3m ..._cut3m.mp4 --hook ..._hook.mp4
```

One frame to check the setup (about 10 s):

```
cd engine-v2/freq004 && F004_ASPECT=v xvfb-run -a python3 chunkrender.py /tmp/t --engine engine3 --scale 0.3 --first 4200 --last 4201
```

Captions:

```
python3 linecaptions.py ../../freq/tracks/004_I_TAKE_CARE_OF_MYSELF/prep/songmap.json OUT --number 004 \
  --title "I TAKE CARE OF MYSELF" --title-lines 'I TAKE CARE\NOF MYSELF' --key myself \
  --lyrics ../../freq/tracks/004_I_TAKE_CARE_OF_MYSELF/lyrics.txt --cut3m 50.6:173.3193 --short 127.4:57.7731 --hook-clip 127.4:19.2577
```

Render cost: about 4.2 min of CPU render per second of video per aspect at scale 0.9 with up to 10 motion-blur
subframes; about 17 h for both 3:45 masters on a 4-core container. The masters are about 4 GB each and are not in git.
