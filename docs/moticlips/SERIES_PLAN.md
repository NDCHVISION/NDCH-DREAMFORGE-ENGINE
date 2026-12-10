# NDCH MOTICLIPS: series plan (002 to 011)

MOTICLIPS are motion reels built from five-slide NDCH art carousels. 001 THE ASCENT (weight, stone, stairs, forge) set the bar; RESONANCE (tuning forks, holding your note) came before it. Each new MOTICLIP must beat the last one and must not repeat a world, an element or a lesson already used by MOTICLIPS, the NVS reels (FAITH through SOUNDING) or THE RECALL.

Made one at a time, in this order. The order alternates warm and cold worlds, human and animal, peak and quiet, so no two in a row feel alike. Any of them can move if a better idea comes up.

| No. | Title | World (no repeats) | Idea | Closing line |
| --- | --- | --- | --- | --- |
| 002 | THE DRAW | Storm ridge, black horn bow inlaid with gold | The setback is the draw: being pulled back is stored power | It only looked like retreat. |
| 003 | THE GOLD SEAM | Black lacquer and gold: a warrior's broken war mask mended kintsugi style | Your breaks are where the gold goes | Mended is not the same as weak. |
| 004 | THE HUNT | Night snow forest, a lone wolf, no people | Patience is a weapon; the strike is one second of a very long wait | Hunger knows how to wait. |
| 005 | THE BRIDGE | Mist chasm, a man laying his own planks as he crosses | Build the way while you walk it; nobody hands you the other side | Build it while you cross it. |
| 006 | THE GLACIER | Ice cathedral, blue against a low gold sun | Slow is not weak: the slowest force carves the deepest valleys | Slow carved the valley. |
| 007 | THE ECLIPSE | Salt desert, the sky going dark at noon | Your light did not leave; something passed in front of it | The sun never moved. |
| 008 | THE ARENA | Empty sand arena after the crowd has gone | The crowd leaves; the scars and the skill stay with you | They came for the show. You stayed for the skill. |
| 009 | THE WELL | Dry plain, a man digging before the drought | Dig before you are thirsty; preparation is invisible until it is everything | Dig before the drought. |
| 010 | THE FALCON | Desert cliffs, a falcon and its keeper | Discipline is what lets you fly far and still come back to yourself | Freedom is a trained return. |
| 011 | THE TORCH | Night relay across generations of runners | Carry it further than it was handed to you (Legacy Engineered) | Carry it further. |

Lines are working drafts; each is rewritten and measured against 001 when its brief is written.

## What every MOTICLIP from 002 does better than 001

001 took nine versions to fix problems that started in the stills. From 002 they are solved before anything is generated:

1. **Composed for every format at once.** Slides are generated tall (2:3) with the subject inside a safe core that survives both the 4:5 carousel crop and the 9:16 reel crop. 001's v1 lost 20 to 30% of each slide (the emblem, the forge worker) and needed outpainting to recover.
2. **Textless art, type set in code.** ChatGPT and Runway smear and double letters. The art is made with no lettering; the lines are set in code (hub caption rule), as RECALL S2 already does. 001 v9 had to clean letters out of every clip.
3. **Anatomy and physics are graded with the art.** ChatGPT grades each slide for correct anatomy, grip and physics as well as beauty. 001's CARRY slide had the stone where his head should be and had to be remade from scratch (v8).
4. **Every slide with a figure is planned as a real shot.** Image-to-video for the whole frame from the start, not a still with a moving patch (001 v3 to v9). Runway prompts go to the user for review before any credits are spent; the free Wan lane is the fallback.
5. **Wow from frame one, peak, valley, peak.** First frame already in motion (opening rule), a planned rhythm of peaks and quiet beats (DIRECTION rule 35), and a loop where the last frame leads back into the first.
6. **Sound designed with the picture.** Foley tied to the action (string, wind, impact), the bed cut so a hit lands on every cut, -14 LUFS, -1 dBTP or lower.
7. **Covers** in the fixed MOTICLIPS chat (assets/covers/moticlips/README.md), metaphorical, graded 9.5+, exact logo composited in code.

## Steps for each MOTICLIP

1. Brief in `art/<slug>/BRIEF.md`: idea, research, references, five slides, lines, motion and sound plan.
2. Slides in ChatGPT (NDCH_SYMBOLS_REALITY), one at a time, graded 9.5+ including the anatomy and physics check; emblem composited in code.
3. Carousel files to `assets/artifacts/`, plus 9:16 TikTok photo versions.
4. Motion: margins outpainted, depth, real image-to-video shots (prompts shown first), transitions from `TRANSITIONS.md`.
5. Sound: bed from the Suno library (an unused take), foley, house narrator VO.
6. QA: framing pass, contact sheet, loudness, loop seam, CRF 18 or better.
7. Cover in the fixed chat, post kit in `posts/artifacts/`, schedule the night before.
