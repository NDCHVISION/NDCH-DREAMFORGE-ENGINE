# cinetic: creative uses in NDCH

A menu, never a requirement. Each idea uses tools that are free and local.

## 1. The rhythm map, before money is spent

Rule 35 wants peak, mellow, peak. Today that is judged after the render. Run `ndch_check.py --report-only` on the **animatic** instead: the free-lane stills or plates cut to the voice track with the planned transitions. The rhythm map shows where the peaks fall against the lines before a single Runway credit goes out. Move a peak, then generate.

## 2. Outlier teardown, by rhythm

hook-lab's outlier scan picks peer reels worth studying. When the owner saves one locally (no scrapers), run the check on it with `--report-only` and lay its `rhythm.png` next to ours. Where does a reel that held viewers put its first peak, how long is its valley, does the caption change before or after the cut? That is the comparison Gemini cannot give with a number.

## 3. Suno take shootout

Every reel gets about six Suno takes. `take_shootout.py` plays them all against the same rough cut, level-matched, so the loudest take never wins by volume. Use it for every reel, REALMS and FREQ song pick, and to give unused takes a second hearing against a new picture.

## 4. Two hooks on one clock

`study.py --pair` puts two openings side by side with one event (the first word, the first cut) at zero. Use it for Trial Reels A/B pairs, for the old and photoreal REALMS 001, and for checking a new hook against the best-performing reel's opening.

## 5. Transitions with a reason

cinetic's effects toolbox (`upstream/skills/cinetic-studio/references/effects.md`, `scripts/fx.py`) has eight compositing transitions: resolution cut, advancing matte, open a seam, moving bands, ink transfer, focus, passing images, light on contact. Several fit the brand directly:

- **Open a seam**: the frame splits along a line in the picture (a crack, a horizon, a pier's edge) and the next shot is behind it. BACKWASH's pier, SOUNDING's ledge.
- **Light on contact**: the moment two things meet lights the cut. Fits a footstep, a hammer, a tuning fork.
- **Advancing matte**: one shot's shape carries the next (the wave that becomes the wall).

Add any that land to `TRANSITIONS.md`, proven on stills first.

## 6. One place to read

cinetic's lettering rule: the caption holds its baseline while the picture travels underneath, even through a cut. It sharpens the caption law in `CAPTIONS.md` and the end scene: the closing line stays put while the scene changes behind it, then the title arrives. NDCH keeps its serif captions; cinetic's sans default does not apply.

## 7. Three openings, then choose

From cinetic's direction: before any generation, sketch three very different first two seconds (open on the outcome, on an interrupted action, on a detail that becomes the whole frame) and pick the most specific one. A cheap step for hook-lab, done on stills.
