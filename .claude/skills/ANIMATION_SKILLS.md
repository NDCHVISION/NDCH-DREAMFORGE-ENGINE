# Animation skills in DreamForge

Which engine to reach for. Every one of them takes the song's binaural master as its only audio and follows the NDCH rules in its own folder.

| Skill | Look | Best for | Cost |
| --- | --- | --- | --- |
| `remotion-motion-graphics` | Clean coded motion graphics: the current REALMS and FREQ videos | Lyric videos, title and end cards, kinetic type | Free |
| `paint-mv` (+ storyboard, animate, render) | Storybook watercolour and ink, with characters and a moving camera | A full painted music video with a story | Free. Engine has no licence: do not publish until settled (see its `SOURCE.md`). |
| `anidoodle` | 32 hand-made styles; pictures that draw themselves | Title cards and hooks that draw themselves, painted or inked worlds, moving covers | Free |
| `animate` | Cut paper, crosshatch ink, riso, sketchbook, or a style matched from references | Storybook worlds with real scene changes, 45–60 s Shorts | Free |
| `huashu-art-motion` | Ink wash, woodblock, paper cut and 30+ art styles | Contemplative realms, animating a cover illustration | Free |
| `code-3d-inserts` | Code-only 3D exploded views with labelled parts, hairline line art (a growing tree, climbing steps), low-poly on request | Reel hooks and inserts, anatomy shots, Shorts hooks, ascent beats, end scenes. Silent 4 s clips: the hub adds audio | Free |
| `cpp-3d-styles` | Cinematic lit 3D in C++: forge fire, lighthouse fog, moonlit silhouettes, summit fly-throughs, luxury product light. 16 NDCH-fit styles in its `SHORTLIST.md` | Reel hooks, REALMS and FREQ scene shots, MOTICLIPS beats, Finance/Tech/Luxury B-roll. Native 1080x1920, silent 6 s studies: the hub adds audio | Free (CPU only) |
| `nano-video` (on trial) | Not a look: a way of writing any coded shot with less code and fewer turns (C++, Blender, Three.js, GLSL) | One-off coded shots where no skill above has the look. Trial shot and scorecard in `docs/nano-video/TRIAL.md` | Free |
| `docs/raea/` (on trial, not a skill) | Any coded look: a Three.js scene, captions and sound in one file, drawn without a browser. About ten times faster a frame than Blender on two CPU cores, with flatter shadows | Nothing yet: undecided. Trial shot, findings and decision rule in `docs/raea/TRIAL.md` | Free |
| `art/resonance-blender/` (a worked project, not a skill) | Blender (Cycles) in code: molten gold, velvet and marble, 300,000 grains of sand forming patterns, a tuning fork that opens into the NDCH mark | FREQ Visualized scenes, logo reveals, art posts. Native 1080x1920; its README says how to retime it to a song | Free (CPU only, hours per 30 s) |

## Timing comes from the song map

Every music video is built on `<track>/mv/songmap.json` (`lib/songmap.ts`): cut on downbeats (`nearestDownbeat`), change scene at the measured section boundaries (`sectionAt`), caption from the aligned lines (`linesBetween`). Never time a shot or a caption by ear or from the style prompt's BPM: Suno does not always hit it (Abundance was prompted at 92 BPM and measures 89.6). Lines the map marks `interpolated` are checked by ear before captions ship.

## Directing

- `cinematic-director`: the plan. Beat sheet, director's book, blocking, shot list with coverage, sound plan, edit timeline, continuity bible. Use it for every storyboard, built on the song map. It also plans Runway shots for the NDCH reels (prompts go to the owner first).
- `CAMERA.md` (repo root): the camera grammar, one move per beat, for Runway prompts and Remotion alike.
- `cinetic`: the stopwatch. Checks the finished file the way a phone decodes it (loudness, true peak, stereo, colour tags, a still opening, still passages, straight cuts) and draws a rhythm map of motion peaks against the captions. Also a Suno take shootout and side-by-side hook comparison. Run it on every render before release, and on the animatic before spending credits.
- `edit-flow`: the joins. What carries the eye and the ear across each cut (motion, speed, shape, gesture, spanning sound, pulse, music drops) and the pacing between peaks and holds. Use it to write every `clip_transitions` note and the sound plan, and as the flow pass before `gemini-review`.
- `pickup-lane`: the patch. One beat wrong in a finished cut (an early reveal, a glitching hand, a stall)? Replace only that stretch from the cut's own frames, audio untouched, joins checked (rule 41). Try it before regenerating a clip.
- `video-shotcraft`: the recipe book. 124 Remotion shot cards (camera moves, reveals, transitions, type). Borrow shots for Remotion videos, title cards and hooks; never its audio.

## How to choose

1. **Start from the song.** What world do the lyrics describe, and does it want a story (characters, scenes) or a mood (one evolving place)?
2. **Story → `animate` or `paint-mv`. Mood → `huashu-art-motion` or `anidoodle`. Words first → `remotion-motion-graphics`. An object or idea taken apart, or one thing compounding → `code-3d-inserts`. A physical, lit 3D world shot (fire, fog, stone, night water, product light) → `cpp-3d-styles`.**
3. **Mix them.** A Remotion lyric video can open on an `anidoodle` title that draws itself, or cut to a painted scene for each chorus.
4. **Prove the look on stills first.** Two to four frames, approved by the owner, before any full render.
5. **One look per realm.** Lettered extras (002B) may share their realm's world from a new angle.

## Not added, and why

- **Handdraw / whiteboard explainers** and **Manim**: teaching formats, wrong for affirmation music. Worth adding if NDCH makes explainer content.
- **Motion (Nano Banana + Kling)**: paid image and video generation. Hold for hook shots on songs that prove themselves; show the prompts to the owner before generating.

Source for the shortlist: the "9 Claude Skills To Create Animations" carousel the owner shared on 2026-11-29.

`code-3d-inserts` came from sina.growthtech's 3D agent-video reel the owner shared on 2026-12-09. The reel's own skill sits behind a comment-for-DM, so the hub uses the open-source MIT pack that builds the same format (see its `SOURCE.md`).

`cpp-3d-styles` came from asharasjad's reel on Peter Gostev's C++ 3D styles repo, shared by the owner on 2026-12-15 (MIT; see its `SOURCE.md`).

`cinetic` came from justinmendez.ai's reel on Leonxlnx/cinetic, shared by the owner on 2026-12-19 (MIT; see its `SOURCE.md`). Only its review tools are used, not its film kit.
