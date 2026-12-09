# REALMS 001 · ABUNDANCE: the anime look for THE CIRCUIT (look brief, Dec 7)

The owner chose on Dec 7 to redo 001 in the cel-shaded anime pipeline (THE CIRCUIT). The Nov 30 cut-paper set and the
Dec 4 engine set are both withdrawn. The story and the shot plan in `SHOTS.md` (PR #400) stay. This brief changes how
it looks. The hard standard (owner, Dec 2): "people are make anime, so with what we do it must be phenomenal".

Board: `look/REALMS_001_anime_look_board.jpg`. The top half is the **target**: the painted 001 design stills from Dec 3
(`ai/stills/`, `ai/refs/`), made from this realm's research (`realms/_reference/001_abundance/RESEARCH.md` in the
project files). The bottom half is **where the CIRCUIT build is now** (the PR #400 preview). Every rendered frame is
judged side by side against the top half at phone size.

## 1. Critic pass on the PR #400 preview

What it gets right: the story beats, the glasshouse silhouette and ribs, the time-of-day arc, the timing on the measured
beats, the cut grammar (no default cuts), and the deterministic code render with no generation spend.

Why it reads as a game, not anime:

1. **The hero is an armoured mannequin.** The Soldier silhouette reads sci-fi, not a keeper, and in daylight a
   pitch-black figure looks like a missing texture. Moves fall back to idle (push, carry, pull, sow).
2. **Plants are crosses of flat green cards.** The sunflowers in the beds and fields read as toy props (stiff stems,
   flat rectangles for leaves, a disc for a head). The target has dense, layered foliage with painted leaf shapes.
3. **Floors and ground are one flat fill.** Brown aisle and grass carry no brick, moss, soil, worn path or gradation.
   The target's brick floor with moss joints and mullion shadow bars is half of its charm.
4. **No cast shadows.** The ribs never throw their bar shadows across floor, beds and figure. That single effect is
   what makes the target frames read as sunlit glasshouse.
5. **The glass is invisible.** Thin grid lines only. No pane edges catching light, no cream haze in the glass, no
   algae or wavy panes. The house reads as a wire cage.
6. **Skies are flat gradients.** No painted cloud masses, no warm-to-cool sky gradation, no aerial perspective on the hills.
7. **Grade is flat.** Midday frames are a grey-green wash; pre-dawn is a lavender wash (an ANTI on the Dec 3 board).
8. **Black linework everywhere.** Modern anime linework is dark brown, thinner on far objects.
9. **The interior is empty.** The target is full: terracotta pots on slatted staging, a workbench, seed envelopes,
   tools, a chair, a crate. PR #400 has raised beds and one table.

## 2. The look in one line

A Ghibli-painted Victorian glasshouse lit like a Shinkai morning: cream, gold and deep brown, green only as living leaves,
long bar shadows from the iron ribs, and a keeper in colour who works with her hands.

## 3. The keeper

- **Who:** the 001 keeper from the design sheet (RESEARCH.md §4, `ai/refs/keeper.png`): a Black woman about thirty,
  deep dark-brown skin with warm undertones, locs tied back, cream linen shirt with rolled sleeves, rust canvas apron,
  olive trousers, brown work boots. Calm, competent, unhurried. Never framed by her body.
- **Model:** a Mixamo adult woman in practical clothes, bound to the moves the scene loads (`keeper.glb`,
  `keeper_<move>.glb` for idle, walk, run, climb, push, carry, pull, sow, look) with `bind.mjs`. Files stay out of git.
- **Colour, not silhouette, in daylight.** Recolour her materials in the toon shader to the palette below. Use the
  ink silhouette with a gold rim only where she is truly backlit (the pre-dawn track, the night vigil, the doorway
  against the lit hall). A two-tone cel ramp (lit / shade) with a warm specular sheen on cheekbone, forearms and nose
  bridge, so dark skin never goes grey (Pixar *Soul* finding, RESEARCH.md §3). Skin shade colour is red-brown, not grey.
- **Motion:** every move has a purpose (push the door, carry a pane, pull the bell rope, sow, climb). No idle
  fallbacks in the final. Character on twos (the scene already steps her at 12 poses a second), camera on ones.

## 4. Palette and grade (from RESEARCH.md §2)

| Role | Hex |
| --- | --- |
| Cream (paper, highlight roll-off, glass in full morning) | #F5F2EB |
| Gold (brass, lit edges) | #C6A94F |
| Hook gold (sun shafts, rim, chorus light only) | #E8D08A |
| Brown 2 (bench, soil, shadow mid-tones) | #4A3022 |
| Deep brown (shadow floor, iron in shade, LINEWORK) | #3E281C |
| Leaf olive / leaf shadow | #6F7F4A / #2F3A24 |
| Terracotta (pots) | #B0643E |
| Rust (her apron, the one accent) | #9A4A2A |
| Rain blue / pre-dawn glass (intro only) | #5F7480 / #8FA3AE |
| Black floor (never pure black) | #1A120D |

Rules: shadows are warm brown, never grey or teal. Intro about 70% cool, crossing to warm when the sun clears. One
saturated accent per frame. Summer comes from light-to-shadow contrast, not saturation. No soft-glow haze: light reads
through shape and value (*Spider-Verse*: "We were against glow").

## 5. Fix list for the scene (`freq/circuit/realms_001.src.html`)

Do these in order; each one is checked on stills before the next.

1. **Cast shadows from the ribs and mullions.** Shadow map on the sun light (PCF, 2048 or 4096, a tight shadow camera
   around the glasshouse), ribs, mullions, doors, staging and the keeper cast; floor, beds, staging and keeper receive.
   Shadow colour is deep brown (#3E281C) multiplied over the lit colour, a hard edge (Guilty Gear Xrd treats shading
   as a hard threshold, then sets the shaded colour by hand). Long bars across the aisle at sunrise and afternoon.
2. **Toon ramp with two tones and a hand-set shade colour** per material (lit colour × tint), instead of one grey ramp
   for everything. Guilty Gear Xrd: base colour for lit, a tint for shade, threshold offset per material.
3. **Brown linework.** Outline colour #3E281C (not near-black), thickness falling off with distance; no outline on
   glass, sky, rain or light shafts.
4. **Glass that reads.** Each pane gets a cream-white edge highlight on the sun side, a faint cream haze
   (opacity rising with the sun), a few wavy and algae-lined panes, rain beads in the intro. Iron ribs get
   decorative scroll brackets at the eaves, as in the target.
5. **Fill the interior.** Slatted wooden staging both sides of the aisle with rows of terracotta pots (instanced,
   2–3 sizes, slight colour variation), leafy plants in them; workbench with the ledger, seed envelopes, a trowel,
   twine; a chair and a crate by the door. Keep the beds only if they read as planted, not as boxes.
6. **Brick floor.** A shader brick pattern on the aisle (herringbone or running bond) in warm brown-reds, moss in the
   joints near the beds, worn lighter down the centre line.
7. **Plants worth looking at.** Replace the leaf crosses with leaf clusters of real shape (heart and lance cards with
   a painted alpha), two to three greens per plant, backlit leaves glowing yellow-green when the sun is behind them.
   Sunflowers: a bending stem, 4–6 drooping leaves, a head with a dark disc and a ring of separate petal cards that
   overlap, heads facing east, height and tilt varied. Far fields become painted bands of gold and green with
   aerial-perspective haze (no visible instancing pattern).
8. **Painted sky.** A sky dome with layered cumulus masses painted in two or three flat tones with soft edges,
   warm-lit undersides at sunrise and dusk, the gradient running cream near the sun to dusty blue overhead. Hills fade
   to the sky colour with distance.
9. **Ground outside.** Grass with patches of two greens and dry gold, a worn dirt track with edges, hedgerow trees as
   painted blobs with a lit side, not cones.
10. **Grade.** Warm brown shadow lift, cream highlight roll-off (no clipped whites), gentle vignette, fine grain.
    Bloom only on the sun disc and the lamp bulbs. Kill the lavender wash: pre-dawn is rain blue and pre-dawn glass.

## 6. Success criteria (checked before the owner sees anything)

| # | Criterion | How it's measured | Pass |
| --- | --- | --- | --- |
| 1 | Reads as an anime film, not a game | Each still at 270×480 beside the closest target frame on the board | All stills |
| 2 | Bar shadows | Rib and mullion shadows visible on the floor in the sunrise, noon and afternoon stills | 3 of 3 |
| 3 | Keeper | In colour, brown-skinned, apron and shirt readable; no idle fallback in the motion test | Stills and test |
| 4 | Palette | Shadows warm brown (mean shadow hue in the red-orange range), no lavender cast in daylight frames | All stills |
| 5 | Plants | No flat crosses or visible tiling at phone size | All stills |
| 6 | Purposeful movement | Push, walk and pull read as intended moves; nothing danced or posed soft | Motion test |
| 7 | Phone legibility | Keeper readable at 270×480; first frame of every reel mean luma ≥ 45/255 | Thumbnail check |
| 8 | Cost | Measured sec/frame at 1080×1920; the full 4:58 at 24 fps (7,159 frames) fits a known render window | Timed |
| 9 | Finish (full render only) | H.264 1080p, CRF ≤ 18, -14 LUFS, TP ≤ -1 dBTP, opens on the sung hook and loops | `realms:qc` READY |

## 7. What gets rendered first

Stills: every entry in the scene's `STILLS` list (1080×1920). Motion test: song 3:34.0 to 4:00.0 (doors open on
"Open the door" at 3:36.85, the sunrise reveal at 3:42.2, the field walk, the field bell at 3:54.4), 24 fps, with the
release audio under it. This window is the `_hook` and carries the most weight. Nothing else renders until the stills
and the test pass section 6.

## Sources

- Junya Motomura, "GuiltyGearXrd's Art Style: The X Factor Between 2D and 3D", GDC 2015 transcript:
  https://www.ggxrd.com/Motomura_Junya_GuiltyGearXrd.pdf (hard light threshold, per-area threshold offset,
  base × tint shade colour, inverted-hull outlines with variable width, every frame a key frame)
- 80.lv, Ghibli-style warm environment with hand-painted texture (Nov 2024):
  https://80.lv/articles/how-to-create-a-ghibli-style-warm-environment-with-hand-painted-texture (simple materials,
  hand-painted wear, a light plane for the morning sun ray)
- Creative Bloq, Studio Ghibli textures in 3D:
  https://creativebloq.com/how-to/how-to-create-studio-ghibli-textures-in-your-3d-art (texture variants, hand-placed
  colour patches, warm daylight)
- RESEARCH.md and SOURCES.md for 001 (Dec 3, project files `realms/_reference/001_abundance/`): Oga backgrounds,
  Shinkai light and rain, Hosoda character, Arcane detail on touched surfaces, Spider-Verse on glow, *Soul* on dark skin.

## 8. Look pass 1 (Dec 7): what is in the scene now

The keeper stays Alex (one REALMS protagonist with 002B, all 14 moves bound), recoloured to this brief's palette by
`run/keeper_look.py`. It writes `freq/circuit/keeper_look.png` from `keeper.glb` (git-ignored: it is derived from
Mixamo's texture). The result is deep brown skin with a warm sheen, a rust work jacket (the one accent), olive trousers,
brown boots and a deep brown cap.

| §5 fix | Status |
| --- | --- |
| 1 Bar shadows | Done. The sun casts hard PCF shadows. The glazing bars are real thin iron, so the lattice falls across the brick, the staging and him. The frustum follows him into the field. |
| 2 Two-tone ramp | Done. The ramp is a hard shade/lit threshold. The shade colour is set by a warm cream/brown hemisphere light and the grade. |
| 3 Brown linework | Done. Ink is #3E281C everywhere, and the keeper's outline is brown too. |
| 4 Glass | Done. Cream haze by day, a sun-side edge highlight on the bars, warm bar colour, and faint lead lines. |
| 5 Interior | Done. Two-tier slatted staging replaces the boxes, with terracotta pots in two or three sizes, leafy pot plants, pots along the walls, and a chair and crate by the west door. |
| 6 Brick floor | Done. Running bond in warm brown-reds, worn down the aisle, with moss in the joints by the staging. The wing is bricked too. |
| 7 Plants | Done. Heart-to-lance leaves (six per stem) and sunflowers with a dark disc and two rings of overlapping petals. |
| 8 Sky | Done. Painted cumulus in two tones with lit tops and warm undersides. Rain-blue pre-dawn, cream horizon, dusty blue overhead. |
| 9 Ground | Partly done. Grass in two greens with dry gold patches, a warmer stone apron, and rounder tree blobs. The track edges are unchanged. |
| 10 Grade | Done. Warm brown shadow lift by day, rain-blue shadows before the sun, cream highlight roll-off, lighter vignette, grain, and bloom only on the sun and bulbs. |

Checks: the clipping probe has no hits. In daylight stills the shadow quartile is warm (red > green > blue in every
daylight still). A 1080×1920 frame takes 0.82 s, so the full 7,159 frames take about 98 minutes on the 2-core render box.

## 9. Look pass 2 (Dec 7)

**Fixed: the block he walked through at the start.**
- The granite plinth ran unbroken across both doorways, so in the opening he walked through a 0.55 m sill at the west door. The plinth is now cut at both doors and replaced by a flush stone threshold.
- The door leaves and frames now run down to the floor.
- The open west leaf lies in the hall, so his route in goes round its end.

**Other clipping fixed with a new check.** `window.PROBE2()` tests his hips against the box of every solid prop and every instance. It found three more problems:
- He now climbs mid-tread (0.78 m out), clear of the newel and the handrail.
- The landing is cut back so his head never passes through it on the last turn.
- He steps off the stair to the south, clear of the low treads.
- `PROBE()` now also checks the door leaves at their angle at that moment.

**Other changes:**
- **Keeper.** His aviator sunglasses and earphone cord are removed: `keeper_look.py` writes `keeper_hide.json` (git-ignored) and the scene collapses those triangles. His eyes now read.
- **Plants.** Rounder, thinner stems, and leaves that rise then droop.
- **Far field.** Distant sunflower fields fade to painted bands instead of a speckle pattern.
- **Grade.** A faint paper-and-wash grain, fixed to the frame like a painted cel.
- **Camera.** The track-side shot moved to the open side of the track, away from the fence posts.
