# code-3d-inserts: creative uses across NDCH

An option, never a requirement. Reach for it when a beat in a reel would land harder as a clean, coded image than as a generated shot, and it costs nothing but render time (about 15 s for line art, about 2 min for 3D).

Every idea below is a starting point. Change the object, the words, the timing. The rules in `NDCH_RULES.md` hold for all of them.

## The four looks

| Look | What it is | What it says |
| --- | --- | --- |
| exploded-view | An object lifts apart in layers, each on a gold leader line with a short label | "Here is what this is really made of." Anatomy, exposure, cost, the hidden mechanism |
| line-tree | One gold dot on near-black grows into a hairline tree that splits at every step | "One thing becomes many." Compounding, discipline, choices, legacy |
| line-steps | Hairline steps rise, one dot climbs, an orbit forms at the top | "Small steps, then the view." Ascent, patience, progress you only see looking back |
| low-poly (on request) | PS1-era low-poly scene with dither and snow | Memory, loyalty, waiting, a melancholic beat |

## Where they fit in a reel (rule 35)

- **Hook (0-2 s):** an exploded view already mid-split on frame one is an image the eye has not seen in this feed. Open on the parts in the air, then the first label.
- **Pattern break (every 2-3 s):** a 1-2 s line-tree burst or label pop between generated shots resets attention without breaking the look.
- **The argument shown (rule 35.4):** when a line names a mechanism ("it was built to keep you"), an exploded view makes it visible instead of only said.
- **The valley:** line art is calm. Put it under the line that lands the meaning.
- **End scene / loop:** the tree's lit tips, or the dot at the top of the steps, fade to the reel title and loop clean.

## Ideas by series

**NDCH reels (Cinematic Stoicism)**
- The phone taken apart: "where the hours go", "tuned to keep you", "drains before you do". A discipline or attention reel.
- An hourglass, a compass, a pocket watch or a lock, taken apart with stoic labels (needs a template edit: see "Another object" in upstream `breakdown/SKILL.md`).
- Line-tree under a compounding line: "one rep. / then the next.", "one choice. / every day after."
- Duality reels: two short exploded views back to back, the same object labelled two ways.

**MOTICLIPS**
- line-steps as THE ASCENT's motif in motion, or as a one-beat insert in an ascent-themed clip.
- An exploded view of the carousel's central object as the MOTICLIP's opening frame.

**FREQ and REALMS Shorts**
- line-tree growing on the downbeat of the hook, cut on the song map (`lib/songmap.ts`), lines matching the sung words exactly.
- A gold dot climbing line-steps as a lyric-card background for an affirmation line.

**THE RECALL**
- low-poly for a single memory beat, only if the owner asks for it.

**End cards and covers**
- A still from the exploded view at full split (labels showing) can seed a cover idea for ChatGPT, with the NDCH logo uploaded as usual.

## How to make one

1. Write a spec in the reel's folder (for example `reels/<NNN>/inserts/<name>.breakdown.json`). Formats are in `upstream/skills/<skill>/SKILL.md`. Copy a starting spec from `docs/code-3d/`.
2. Run `python3 .claude/skills/code-3d-inserts/scripts/make_insert.py <look> <spec.json> --snap 3.8` for a quick frame, then without `--snap` for the clip.
3. Check the contact sheet, then hand the clip to the reel's pipeline for audio, transitions, the mark and QC.

## Lessons so far
See `docs/code-3d/LESSONS_FIRST_TEST.md`. Short version: label notes 20 characters or fewer, use the NDCH templates (gold and cream, black-to-gold lock screen), and re-encode to the house standard if a clip ever stands alone.
