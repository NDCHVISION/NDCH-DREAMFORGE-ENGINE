# MECHANICA (seven Blender films, 9:16, 30 s each)

The STRUCK recipe (`art/resonance-blender/`), taken wider: one physical machine per film, and the NDCH mark is always part of how the machine works. Code only, no generation credits, no stock, no voice.

| Film | The machine | Post kit |
| --- | --- | --- |
| FIRST ONE | Fourteen dominoes, each 1.5 times the last. The fall is simulated, not keyed. | `posts/artifacts/015` |
| CUT TO FIT | A pin tumbler lock that works: every pin height is read from the key under it. | `016` |
| OUT OF STEP | A pendulum wave, 12 to 26 swings in 30 s, so the loop is exact by physics. | `017` |
| BY MORNING | A gold spider loses its web and spins it again. Every thread is computed. | `019` |
| WHERE IT LANDED | An hourglass, and the temple the sand was building at the bottom. | `020` |
| HOLD THE CENTER | Five gimbal rings in a storm around a mark that never moves. | `022` |
| DEAD ENDS | A real 75 by 75 maze with the mark laid under it. | `023` |

## Files

- `films/<film>.py`: shots, captions, camera, scene and air for one film. Picture and sound read the same frame numbers from it.
- `clock.py` easing and shots; `kit.py`, `kitshape.py` materials, shapes, the emblem, lights.
- `fx2.c` fog, glow, light shafts, grains, grade. `render.py` Cycles to EXR. `comp.py` EXR to finished frames.
- `snd.py`, `master.sh`: the score, built on `assets/sound/tuning_fork_A440_cc0.ogg`, mastered to -14 LUFS.
- `cover.py`: a cover from a clean frame.
- `farm.json`, `farm.py`, `.github/workflows/mechanica-farm.yml`: renders on free runners when `farm.json` changes on a `claude/mechanica-*` branch. No secrets; nothing is published.

## Run one

```sh
bash art/mechanica/setup.sh work && cd work
python3 ../art/mechanica/render.py first_one 540 960 8 ren "[0,300,600]"
python3 ../art/mechanica/comp.py first_one still ren "[0,300,600]" 960     # sheet_first_one.jpg
bash ../art/mechanica/master.sh first_one                                   # first_one.wav
```

A whole film: put `{"film":"first_one","w":1080,"h":1920,"spp":10,"jobs":14,"keep":false}` in `farm.json` and push to the branch. The parts come back as run artifacts and join with the ffmpeg concat demuxer.

## Lessons

- **Sand under warm light reads as skin.** A smooth lit mound with a hole in it is the worst case. Look up at the stream instead, and break the surface with grain.
- **Fog over thin threads wears dark halos.** Close the depth pass over anything thinner than the fog can see (`ZSHARP`).
- **A camera that chases its subject blurs everything else.** Slow the subject and shorten the shutter (`SHUT`).
- **A sphere with a cap is a Christmas ornament.** Turn a plumb weight.
- **Show the big one land.** Cutting away to dust hid the payoff the whole film was building.
- **Put a coin next to anything called small.**
- **Dress the back of a door that opens.**
