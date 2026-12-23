# 036 SOUNDING: Gemini on the motion tests (2026-12-22, Gemini app, Neon)

Rough tests: no voice, music or captions. Rule 42 starts at 038; this was run early because the owner asked.

| Score | Hook | Picture | Pace | Story | Ending | Overall |
| --- | --- | --- | --- | --- | --- | --- |
| Test 2 (45 s) | 5.5 | 7.0 | 5.0 | 6.0 | 5.5 | 5.8 |
| Test 3 (36 s) | 6.5 | 6.0 | 5.0 | 5.5 | 4.5 | 5.5 |

## Triage

| Finding | Used or rejected | Why |
| --- | --- | --- |
| She stands still for the first 14 s | Used in test 3 | She now moves at 6.6 s |
| The cave shows before the ring lights it | Used in test 3 | Darkness between rings cut by more than half |
| Glasses and tan boots in the last shot | Used in test 3 | Late start on the clip; boots darkened |
| No loop | Used in test 3 | The last ring closes to black, the opening starts in black. Round 2 still calls it a jolt |
| She is missing from the wide cave shots | Open, needs a new shot | No existing take has her moving through the wide cave |
| Top-down looks illustrated, silhouette differs | Open, needs a new shot | Both sets of top-down takes are off |
| The exit looks like a sci-fi portal | Open, needs a new shot | Every existing take has the electric blue crack |
| Rings look pasted on her face | Open, fix in code | Light her skin by its shape and soften the ring line |
| Middle repeats | Open | Falls away once the new walking shot replaces the empty caves |

Same edit, better cuts, no higher score: the limit is now the footage. Three new shots, prompts below, for the owner to see first.

## Shot prompts (not generated)

Her, in every prompt: a woman in her thirties with light-brown skin, close-cropped black hair, a fitted dark olive field jacket with the collar up,
dark grey trousers and worn dark brown leather boots.

1. **Through the narrows** (replaces the empty caves). Photoreal vertical film still. Seen from behind at waist height, [her] walks forward through a tight
   passage of wet black limestone, one shoulder close to the rock, arms low. The passage opens into a larger dark chamber ahead. Soft cold ambient light just
   strong enough to read the rock texture, no lamp, no sky, no opening. Shallow water on the floor. Fine film grain. Motion: the camera follows slowly behind
   her at her pace; she takes three steady steps; the water ripples a beat after each step.
2. **From above** (replaces the top-down). Photoreal vertical film still. High overhead view straight down onto the floor of a vast dark cave: wet black stone,
   shallow pools, real rock texture. [Her], small in the centre, seen from directly above, close-cropped hair, fitted jacket, walking toward the top of the
   frame. Low even cold light, no lamp, no sky. Fine film grain. Motion: camera locked; she walks four steady steps; ripples spread behind her.
3. **The way out** (replaces the blue crack). Photoreal vertical film still. Seen from behind at a low angle, [her] walks out of a dark cave toward a natural
   rock mouth full of warm gold-white dawn haze. Wet black stone floor catching the warm light, dust in the air, rough real rock edges. Fine film grain.
   Motion: slow push in behind her; she keeps walking until the warm light surrounds her; haze drifts a beat after she passes.

# Round 3 (test 4, 30 s, with the three new shots, 2026-12-22)

The owner approved the three prompts. FLUX stills and Wan 2.2 clips on the free lane, 0 credits. Overhead redone from behind and above
because the first set showed a different-looking face. Clips: `reels/express/recuts/036_SOUNDING/new_shots/`.

| Hook | Picture | Pace | Story | Ending | Overall |
| --- | --- | --- | --- | --- | --- |
| 4 | 6.5 | 5.5 | 6.5 | 5 | 5.5 |

Gemini stopped part way through its list of five changes. Findings used next:

| Finding | Decision |
| --- | --- |
| Open on the footstep or the overhead ring, not the mouth | Use. The overhead is its favourite shot |
| Lips tuck in on the last close-up | Use. End on steady eyes |
| Same corridor shot twice, 7 s | Use. Keep one, 3 s |
| Overhead 5 s, exit 4 s | Use. Cut each to about 2.5 to 3 s |
| Ring faces the lens in the wide cave | Use. Draw it along the floor and walls (`scripts/sound_rings.py` has the depth method) |
| Short boots in close-ups, tall boots in wides | Use. Drop or crop the short-boot close-ups |
| Lake, passage, rock floor and tunnel look like different places | Rejected in part. She is crossing a cave; one grade ties them together |

Three rounds is the cap (rule 42). The three tests scored 5.8, 5.5 and 5.5 while the cut changed a lot, and all were silent, so the overall
number is not a useful guide at this stage; the notes are. Next check: with voice, music and captions.
