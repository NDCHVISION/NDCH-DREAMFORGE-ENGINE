# THE CIRCUIT: render quality, hard rules

Owner's order (2026-12-07): every finding that raised a render's quality becomes a hard rule, so later renders start
at that bar instead of re-learning it. Written from the REALMS 002B production pass (`realms/tracks/002B_SOVEREIGN/mv/SHOTS.md`,
"Production pass"). Applies to every THE CIRCUIT scene (`freq/circuit/realms_*.html`) and every plate rendered from one.

**Enforced in code.** `freq/circuit/qc_circuit.mjs` runs checks Q1–Q6 on a scene in the browser. `render_realms.mjs`
**refuses** to render plates (any side 1080 px or more) unless `qc/<scene>.qc.json` passed for the scene's current
SHA-256. `circuit-quality.test.ts` (run by `npm test` in CI) fails any PR whose scene changed without a fresh passing
report, or that removes the gate or loosens a threshold. Rules marked *review* are checked by a person on the stills and
preview, and each render's PR says how they were met.

## C. Checked by machine (qc_circuit.mjs)

| | Rule | Why (what went wrong before) |
|---|---|---|
| C1 | The scene exposes `window.QC`: `hero`, `cam()`, `start`, `end`, `pose(t)`, `shots`, `barriers`, and `reveals` if any. Barriers list every solid he could pass through (glass, walls, rails), each with its real openings. | Without it nothing below can be proven. |
| Q1 | It loads with no page errors. | |
| Q2 | The hero is 1.6–2.0 m tall. **Scale any rig to real height in code** (Mixamo FBX arrives in centimetres). | Alex first loaded 175 m tall. |
| Q3 | His lowest foot is 0–0.30 m above his root at every sample: no sinking, no floating. | Zeroing hips tracks per axis sank the Soldier into the floor. |
| Q4 | **No bone moves more than 0.35 m between frames at 24 fps inside a shot** (camera cuts excepted). | Pose pops at phase changes, a 166° facing flip in a wide shot, a 0.5 m drop on a ground step, snaps at path corners, and skipped poses from rounding the pose clock off the frame grid. |
| Q5 | His hips never cross a barrier away from its openings. | He once walked through the lantern glass and the tower wall. |
| Q6 | Every shot that aims at him keeps his head or hips in frame in at least 80% of samples. A shot that deliberately leaves him (a reveal) is listed in `QC.reveals` with its reason. | Kneeling moved his head out of the clockwork shots; door travel carried him out of `to_door`; he sat half out of `lens_keeper`. |

## M. Motion (how the code must be written)

| | Rule |
|---|---|
| M1 | The figure animates **on ones** for plates. No pose-clock rounding: rounding to a grid offset from the frame grid skips poses. |
| M2 | **Crossfade every change of move** (0.4 s for the pose) and **ease facing and footing** (0.8 s) from where the last phase left him, except on a camera cut. Never switch a blend weight hard. |
| M3 | Routes turn **into** corners: take heading from a look along the route either side, never from the current segment alone. |
| M4 | Height on uneven ground is smoothed along his path (the 002B woods path averages 1.8 m). |
| M5 | Moves with root travel are either **detrended** (first-to-last hips drift removed along the track's own axes; never zero an axis) or **kept**, in which case the next phase starts exactly where the clip leaves him (computed from the clip, like `push2End`). |
| M6 | Cameras aim at his **hips** (`heroBody`/`heroHead`), not his root: the body can be a metre from the root mid-move. |
| M7 | The cast stays purposeful (`DIRECTION.md`, hub rule 5): walk, climb, push, brace, kneel, work. No dancing or soft poses. |

## L. Look

| | Rule |
|---|---|
| L1 | **Ink line pass on**: depth + view-normal prepass and Sobel-style lines (creases, overlaps, ridgelines) on top of the hull outlines. Line weight scales with frame height; lines fade with distance; sky, water, rain, beams, glass and particles stay unlined. FXAA last. |
| L2 | **No hard-edged procedural blocks.** Hashed cells (rain, sparkle, streaks) are shaped inside each cell: narrow, tapered, soft-ended. The 002B beam rain read as 2 m slabs at 1080p until reshaped. |
| L3 | *review* Check **full-resolution stills in both shapes** (1920×1080 and 1080×1920) before the plates. Some flaws only show at 1080p. |
| L4 | People on screen are brown-skinned or racially ambiguous; the ink silhouette with a motivated rim light is the house figure look. |

## P. Process

| | Rule |
|---|---|
| P1 | *review* **References before code**: gather reference images and the technique sources (for linework, for example: the Moebius-style depth/normal Sobel method, screen-space outlines with antialiasing, the manga-rendering course's distance-faded lines) and name them in the PR. |
| P2 | *review* A **low-res full-song preview** (360×640, 8 fps, with the mastered audio) plus a contact sheet is reviewed by the owner before any plate render. |
| P3 | `node qc_circuit.mjs <scene>` passes and its report is committed with the scene change (CI checks it). |
| P4 | Plates: 24 fps, JPEG 0.95 frames, encoded CRF 12 for the masters, then the release encode (H.264 1080p, CRF ≤ 18 or 10 Mbps+, −14 ±1 LUFS, true peak ≤ −1 dBTP) and `npm run realms:qc` READY on the exact upload files. |
| P5 | Any window re-rendered after a fix (a shot re-framed, say) is re-rendered in **both** shapes, and QC runs again first. |
| P6 | Every finding that raises quality on a later render is added here as a rule, with its check in code where one is possible. |
| P7 | A QC failure that a direct measurement contradicts is a **checker bug: fix the checker** (with the measurement in the PR), never wave the file through. 002B: `realms:qc` looked for `binaural_core reboot.report.json` and failed a correct Short. |
| P8 | Long renders write numbered frames and **resume from the last good frame** after a restart (verify the last few files decode, then render `from` that time); never restart from zero. |
