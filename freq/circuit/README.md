# THE CIRCUIT engine (FREQ, code-only anime)

A cel-shaded 3D anime engine written in three.js and rendered frame by frame in headless Chrome. It costs no
generation credits and draws the way a game does, so a 3:45 song at 1080x1920, 24 fps renders in about 50 minutes on
4 CPU cores (about 0.55 s a frame). Built for FREQ 004 (treatment: `freq/tracks/004_I_TAKE_CARE_OF_MYSELF/TREATMENT.md`)
and meant for reuse across FREQ (yt-freq) and REALMS.

Proof: a 15 s test, the rain walk (song 0:00) cut on the bar to the underwater drop (song 2:12), approved by the owner
on 2026-12-05 ("phenomenal compared to what was created earlier").

## What's in it

| File | What |
| --- | --- |
| `scene.html` | The scenes and timeline. Shot A: night street in rain (sodium lamps, lit windows, wet-street reflection, rain streaks and splashes, dolly back with a push-in). Shot B: underwater drop (gold light shafts, particles, a gold frequency ring launched every beat, a 3-frame anime impact frame with radial speed lines, kaleidoscope fold that keeps the centre whole). Post: bloom, anime grade, vignette, grain. |
| `render.mjs` | Renders `scene.html` deterministically: `node render.mjs <outDir> <w> <h> <fps> <from s> <to s or end> [step]` writes numbered JPEGs. |
| `convert.mjs`, `convert.html` | Mixamo FBX to GLB (skin, rig, textures at 1K, one named clip) with three.js's FBXLoader and GLTFExporter, no extra tools: `node convert.mjs <outDir> file.fbx ...` |
| `bind.mjs` | Puts a skin on each move: `node bind.mjs <outDir> <character_skinned.fbx> anim_<character>_<move>.fbx ...` writes `<character>_<move>.glb`. Export moves from Mixamo without skin (about 400 KB each) and the character once with skin. |
| `setup.sh` | Installs three.js and fetches the stand-in rigs. |

The page needs a local web server in this folder (`python3 -m http.server 8765`), and Chrome with SwiftShader
(`render.mjs` passes the flags).

## Rules it follows

- **`CIRCUIT_QUALITY.md` (repo root) is binding:** run `node qc_circuit.mjs <scene>` and commit `qc/<scene>.qc.json`
  before any plate render. `render_realms.mjs` refuses plates without a passing report, and CI fails a scene change
  that skips it.

- Hub rule 5 (`DIRECTION.md`): no dancing, no soft poses. Motion is purposeful (walk, run, strike, kneel, swim); the beat
  drives the world, the light and the camera.
- Casting: the hero is recoloured brown-skinned, charcoal gear.
- The ink silhouette with a gold rim light (`inkMat`) is the house look for the figure; the gold rim only on the side
  facing the key light.

## Characters: Mixamo, kept out of git

The hero is Adobe Mixamo's "James" (backup "Leonard"), with Mixamo moves. Mixamo is royalty-free for films and videos,
but its terms forbid handing out the raw files, and this repo is public. So the converted `.glb` files live in the
yt-freq channel's files under `freq/mixamo/`, never here (`.gitignore` blocks `*.glb` and `*.fbx`). The test render
used the three.js example Soldier rig as a stand-in.

## Encode

```
ffmpeg -framerate 24 -i frames/f_%05d.jpg -i <binaural mix>.wav \
  -c:v libx264 -preset veryfast -crf 18 -maxrate 16M -bufsize 32M -pix_fmt yuv420p -c:a aac -b:a 320k -shortest out.mp4
```

Then `npm run freq:qc` on the exact upload files.

## Next

Swap the stand-in for James, then build the gym, ridge, lake and home worlds per the FREQ 004 treatment, the
cut-on-movement transitions and the end card.
