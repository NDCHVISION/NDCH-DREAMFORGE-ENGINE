# MECHANICA (seven Blender films, 9:16, 30 s each)

MECHANICA is its own series since Dec 30, 2026. Order, slot, playlist and cover rule: `docs/MECHANICA_SERIES.md`.

The STRUCK recipe (`art/resonance-blender/`), taken wider: one physical machine per film, and the NDCH mark is always part of how the machine works. Code only, no generation credits, no stock. Narrated on the free voice lane since Dec 23, 2026.

| Film | The machine | Post kit |
| --- | --- | --- |
| FIRST ONE | Fourteen dominoes, each 1.5 times the last. The fall is simulated, not keyed. | `posts/artifacts/019` |
| CUT TO FIT | A pin tumbler lock that works: every pin height is read from the key under it. | `020` |
| OUT OF STEP | A pendulum wave, 12 to 26 swings in 30 s, so the loop is exact by physics. | `021` |
| BY MORNING | A gold spider loses its web and spins it again. Every thread is computed. | `023` |
| WHERE IT LANDED | An hourglass, and the temple the sand was building at the bottom. | `024` |
| HOLD THE CENTER | Five gimbal rings in a storm around a mark that never moves. | `026` |
| DEAD ENDS | A real 75 by 75 maze with the mark laid under it. | `027` |

## Files

- `films/<film>.py`: shots, captions, camera, scene and air for one film. Picture and sound read the same frame numbers from it.
- `clock.py` easing and shots; `kit.py`, `kitshape.py` materials, shapes, the emblem, lights.
- `fx2.c` fog, glow, light shafts, grains, grade. `render.py` Cycles to EXR. `comp.py` EXR to finished frames.
- `snd.py`, `master.sh`: the score, built on `assets/sound/tuning_fork_A440_cc0.ogg`, mastered to -14 LUFS.
- `voice/`: the narration. `lines.json` holds every line with its real word times, `takes/` the chosen takes, `mix.py` lays them on the captions over the score. To re-voice, swap a take and its times. It also does the three drawings in `art/living-line/`.
- `cover.py`: a cover from a clean frame. `series_cover.py`: the series nameplate over it, same place on every film.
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

- **Check a voice take for what comes before and after the words.** Free Chatterbox takes can murmur for up to a second on either side. Speech to text hides it, because it writes only the words. Cut each take to its word timestamps. Gemini heard it twice before we believed it (EIGHT PEDALS).
- **One bad pixel becomes a white block.** Softened depth can dip below zero at the sky line, the fog returns "not a number", and the glow spreads it. `comp.py` now clamps the depth and heals any bad pixel.
- **Let the last sound ring into frame one.** A score that ends on time still leaves a hole at the loop. Carry the reverb of the last second over the seam.
- **Show the cause touch the thing it moves.** KEEL's wave passed over the ship and the ship turned anyway. Gemini scored it 8.8 and never said so; the owner asked at once. Ask a cold viewer "what made that happen?", not only for a score.
- **Never swap loose sand for solid sand.** Let it pour and fill from the bottom, even when the shot lasts a second.
- **When a splice is built from parts, assert that no frame is missing.** A gap kept an old caption on screen for half a second.

- **Sand under warm light reads as skin.** A smooth lit mound with a hole in it is the worst case. Look up at the stream instead, and break the surface with grain.
- **Fog over thin threads wears dark halos.** Close the depth pass over anything thinner than the fog can see (`ZSHARP`).
- **A camera that chases its subject blurs everything else.** Slow the subject and shorten the shutter (`SHUT`).
- **A sphere with a cap is a Christmas ornament.** Turn a plumb weight.
- **Show the big one land.** Cutting away to dust hid the payoff the whole film was building.
- **Put a coin next to anything called small.**
- **Dress the back of a door that opens.**
