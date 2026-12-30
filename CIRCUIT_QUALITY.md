# THE CIRCUIT: render quality, hard rules

Owner's order (2026-12-07): every finding that raised a render's quality becomes a hard rule, so later renders start
at that bar instead of re-learning it. Written from the REALMS 002B production pass (`realms/tracks/002B_SOVEREIGN/mv/SHOTS.md`,
"Production pass"). Applies to every THE CIRCUIT scene (`freq/circuit/realms_*.html`) and every plate rendered from one.

**Enforced in code.** `freq/circuit/qc_circuit.mjs` runs checks Q1–Q13 on a scene in the browser. `render_realms.mjs` and the PC kit's `render_pc.mjs`
**refuse** to render plates (any side 1080 px or more) unless `qc/<scene>.qc.json` passed for the scene's current
SHA-256 and comes from the current checker (it holds Q1–Q12). `circuit-quality.test.ts` (run by `npm test` in CI) fails any PR whose scene changed without a fresh passing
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
| Q7 | **No part of him is inside a solid.** Every box-shaped solid (steps, treads, jambs, doors, mullions, posts, cases) is tested against his feet, legs, hips, chest, head, arms and hands with the body's own thickness, every 4th frame. Feet may stand *on* a surface (they fail 1 cm into it). A solid he may be inside is named in `QC.passable(mesh)` with its reason. | 002, Dec 14 (owner): **feet through the stair treads**, the open door leaf swinging into his path, arms through the gallery door and mullions, a hand in the clockwork case. |
| Q8 | **A move that handles something puts the hand on it.** Every `QC.contacts` entry (`{ name, t0, t1, bone, target(t), max }`) holds the bone within `max` (default 10 cm; a grip such as a crank knob sets 5 cm, since 10 cm let the hand hover beside the crank, owner Dec 15) of the target through its window. The scene puts the hand there (two-bone arm IK onto the real handle, knob, rail or frame), never a clip that merely mimes it. | 002, Dec 14 (owner): **the crank was wound with his hand nowhere near the lever**; doors opened with no hand on them. |
| Q9 | **He passes a door only when it is open.** Every `QC.doors` entry (`{ name, at(), radius, open(t), min }`) needs `open(t)` ≥ 60% whenever his hips are in the doorway. Doors open because his hand opens them (Q8), not by themselves. | 002, Dec 14 (owner): **a door opened onto solid stone he walked through** (the parapet ran across the gallery doorway) and an **"invisible door"** that opened on its own. |
| Q10 | No white-out, black-out or unreadable dark: frames every 0.75 s may have under 25% of pixels near white, under 60% washed and under 90% near black, and a frame may not stay unreadably dark (mean under 0.05 with 90% of it under 0.08) for 1.5 s (fades and dips into cuts, and `QC.darkOK` windows, excepted). | 002, Dec 14 (owner): the stair entry read as a **white frame**. 002, Dec 15: the fix overcorrected and the climb went black for 2 s (mean 0.03) on the PC render. |
| Q11 | **The camera is never pressed against the set, and the set never hides him.** Every 0.25 s: 35 rays through the frame may not have 40% or more meet a surface within 0.4 m, nor 80% within 1.0 m; in a shot aimed at him, solid set may not hide both his head and hips for 0.5 s or more. Needs `QC.THREE` and `QC.frame(t)`. | 002, Dec 14: the over-shoulder door shot followed him in until **the open door leaf filled the frame** (the white stairwell entry). |
| Q12 | **He never passes through a real surface.** 12 times a second, the segment his hips, chest and head travel between frames may not cross any mesh of the set, glass and every other transparent surface included, unless `QC.passable` names it with its reason. This tests the geometry itself; Q5 only tests the scene's own idea of where its openings are. And he never stands on air: one foot or the other has a surface within 15 cm under it (either foot: on a stair the lower one is the one leaving the tread below). | 002, Dec 15 (owner): **he walked through a wall at the gallery door**. Q5 passed, because the scene's barrier list had an opening there, but the glass cylinder still filled the doorway. Then Q12 found him rising through a solid lantern floor and floating up to 26 cm over the treads and the path. |
| Q13 | **He never goes through himself, and the camera never goes through him.** 12 times a second: no point of his forearms or hands within 7 cm of the line from his lower spine to his upper chest, and the lens never within 30 cm of that line or his head. | 002, Dec 23 (Gemini review): his right arm went through his chest to reach a door handle on his far side (2:34), and the lamp room camera was walked straight through (1:18). Both had passed Q1 to Q12. |
| C2 | Every scene's `window.QC` lists `contacts` and `doors` (`[]` when he handles nothing / passes no door), so Q8 and Q9 can't be skipped by leaving them out. `circuit-quality.test.ts` checks it. | |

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
| M8 | **Reset the whole pose before every frame** when Blender code turns bones by setting `pose_bone.matrix` (IK, sitting, climbing). A clip keys only rotation and position, so the tiny scale that `matrix` leaves behind is never cleared and compounds: `for b in arm.pose.bones: b.matrix_basis = Matrix.Identity(4)` before `frame_set`. FREQ 006's opening shot rendered with a shoe stretched to 4.8 times its length by frame 71. Before a long render, step every shot **in frame order** and fail on any bone scale outside 0.95 to 1.05. Spot stills miss it, because a still starts from a clean pose. |
| M9 | **His body moves at the speed his planted foot allows.** Measure how fast the clip's planted boot travels back under him and drive the body at exactly that speed; pin each stance to one spot (one tread on a stair) and solve the knee to it. Then measure the slide of the planted sole: 0.5 mm a frame or less (`gt.py` in the 002 Blender folder prints it). Judging it from stills misses it. 002, Dec 27 (owner): he "was gliding on ice". The body ran at 0.56 m/s over feet that stepped at 1.2 m/s. |
| M10 | **Nobody stands frozen, and hands close on what they rest on.** A standing figure gets breath, a slow weight shift with the boots pinned, small head turns and wind in his clothes (`alive.py`). A hand at a rail is solved onto the rail and the gap is measured. 002: Gemini marked the still keeper down in every part it saw, and his hand hung beside the rail. |
| M11 | **Anything that floats rides the drawn water.** Take heave, pitch and roll from the same wave function that builds the sea, averaged over the hull (`ride()` in `film.py`), never from a separate timer. 002: the ship bobbed on its own sine and its hull went under for a second. |
| M12 | **Light shafts are mist, not rods.** Keep them under clipping, let them spread and thin with distance, and break them with drifting noise (`beamfix.py`). An overexposed shaft looks hard-edged however soft its profile is. |
| M13 | **Movement must be visible, not just present.** M10 and M12 can pass by measurement and still read as a statue or a solid cone on a phone. Play each standing or beam shot at 360 px wide and normal speed: a viewer who hasn't been told must see breath, coat and head move within 2 s, and the beam travel. If not, raise the amplitude; don't argue with the numbers. 002, Dec 28: `el.py` proved the keeper moved, and Gemini still marked him "frozen like a statue" as a blocker. |
| M14 | **Whatever he carries stays outside his clothes, and its light never pops.** Test the lantern (or any prop) against the coat on **every frame** of every carry shot, stairs included: no overlap, gap over 0. Its light on him may ramp but not jump between frames. 002, Dec 28: the lantern went into the coat in the path walk and on the stair, and the warm light on the coat snapped off for a second. |
| M15 | **Cloth and body carry weight when he walks.** The coat hem lags the hips and settles after he stops; shoulders turn against hips; arms swing. Pinned boots (M9) fix the feet only. 002, Dec 28: feet were right and the stride still read as mechanical in two of four clips. |
| M16 | **A moving hull marks the water.** Bow wave, spray in heavy sea and a trailing wake, scaled to its speed; it also pitches with weight. M11 makes it ride the waves; without foam it still reads as a miniature. |
| M17 | **While he stands, his hips stay between his boots.** Idle clips drift sideways; pinned boots (M9, M10) do not stop the body leaning out past them. Measure hips against both boots on every standing frame (`balance.py`, 001 Blender folder), then view the last second at full size. 001, Dec 29: every foot number read 0.0 mm while his hips ran 5 cm past the right boot, and the coat's open side showed. |

## L. Look

| | Rule |
|---|---|
| L1 | **Ink line pass on**: depth + view-normal prepass and Sobel-style lines (creases, overlaps, ridgelines) on top of the hull outlines. Line weight scales with frame height; lines fade with distance; sky, water, rain, beams, glass and particles stay unlined. FXAA last. |
| L2 | **No hard-edged procedural blocks.** Hashed cells (rain, sparkle, streaks) are shaped inside each cell: narrow, tapered, soft-ended. The 002B beam rain read as 2 m slabs at 1080p until reshaped. |
| L3 | *review* Check **full-resolution stills in both shapes** (1920×1080 and 1080×1920) before the plates. Some flaws only show at 1080p. |
| L4 | Casting is diverse and chosen (any heritage, varied across episodes, named in the prompt); the ink silhouette with a motivated rim light is the house figure look. |
| L5 | **Light stays continuous from cut to cut.** Write one lighting state per section (moon side, sky brightness, weather, lamp on or off, number of beams) and check every shot in it. If the lamp is lit and turning in one shot, every exterior in that section shows the same number of beams, turning, and their sweep crosses him, the balcony and the sea. Rain or a brighter sky starts on screen or on a lyric, never between two cuts. |
| L6 | **No razor horizon and no razor shadow at night.** Mist where sea meets sky, wave sizes that vary, a soft edge on big shadows and a little sky fill in them. |
| L7 | **Flames flicker and lamps warm up.** A flame changes shape and brightness unevenly, with a hotter core; it never just scales. A lamp ramps to full over a few frames, never dark to full on one cut (a flash risk too). |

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
| P9 | **No blatant error reaches the owner.** Before any render is handed to him: Q1–Q11 pass, then the review stills include every door he passes, every handled object (hand on it), every stair or step (feet on the treads) and his body side-on in his costume. A costume never shares the skin's hue under the scene's key light (002's oxblood coat read as a **bare torso** under the warm lamp). |
| P10 | A scene check that hangs (no `window.READY`) is a syntax error first: in a one-line statement a `//` comment swallows the code after it (it cost 002 three times). Put comments at the end of the line, after all code. |
| P11 | The same trap when the swallowed code still parses is silent: 002's gallery door handle reach and the plinth's position and name sat inside comments for a day (Dec 16), so he never reached for the handle and stood on nothing. `build_scene.py` now fails any `//` comment holding code (`x.position = `, `scene.add(`, `if (...) f(`, `const x = `). |
| P12 | A walk clip is made on flat ground. On steps, lift the body by the **stance** foot (the lower one in the clip) and put the other foot on its own tread with two-bone leg IK in the knee's forward plane, spread over time (no instant solves); never lift the whole body by the deepest foot. On a stair, use the climb move with its clock locked to the tread index, at the radius where its stride equals a tread's depth (002: 24 cm at r 1.2). Floors found by raycast need `scene.updateMatrixWorld(true)` before the lift is built. |
| P8 | Long renders write numbered frames and **resume from the last good frame** after a restart (verify the last few files decode, then render `from` that time); never restart from zero. |
| P13 | *review* **Nothing on screen waits.** He is in frame, or entering it, on the first frame of a shot; an insert (watch, chart, gears) has something moving in it; any hold over about 4 s has a reason in the shot list and a camera move or an action inside it. |
| P14 | **Prove one minute before rendering five.** Before the full render of a film, finish about 40 s to final quality with its hardest moments in it (him walking, carrying, standing, and the main light) and send that to Gemini. The rest is not rendered until that piece scores 9 with no blocker, or the owner says go. The last three versions of 002 went to Gemini as finished films and scored 5.3, 6.1 and 6.4: stiff keeper, solid beams and long holds came back each time. |
