# MOTICLIPS 005: NO WAY ACROSS (brief; first planned as NO OTHER SIDE)

## Current story (v6, Dec 29, 2026). This section wins over everything below it.

A setback breaks one board, not everything he built. Title **No Way Across 🪵**, cover line ONE BOARD BROKE. THE BRIDGE HELD.

| Time | Picture | Line |
| --- | --- | --- |
| 0.0 to 1.9 | Reaches out over the drop with a board, two bare ropes ahead | No way across. |
| 1.9 to 3.8 | Sets the board | So you make one. |
| 3.8 to 5.4 | Wind and rain | (silent) |
| 5.4 to 6.1 | His boot on a whole board, then it snaps | One board breaks. |
| 6.1 to 8.4 | Falls, the line on his tool belt catches him; every other board is still up there | The bridge doesn't. |
| 8.4 to 9.8 | Hauls himself back up through the gap | (silent) |
| 9.8 to 12.2 | Three hammer blows on the beat | (silent) |
| 12.2 to 15.0 | Steps onto rock, the whole bridge behind him | You didn't have to start over. |
| 15.0 to 16.8 | Title, then the loop | |

The fall and swing (reel/hang.py), the climb and the hammer (reel/hammer.py) are code on stills, so rope, line, gloves and nail behave.

# First brief (Dec 27), kept for the research, world and locks


Cover title **NO OTHER SIDE**; hook title (YouTube and captions) **You Built Every Step You Took 🪵**. Slot: reel Sat Jan 16, 2027, 11:00 AM CT; carousel Tue Jan 26, 7:00 AM CT (docs/moticlips/RELEASE_PLAN.md).

**Idea.** A man crosses a chasm full of mist on a bridge that does not exist until he builds it. He carries the planks, lays one, nails it, steps onto it, lays the next. Nobody built the far side for him. Build the way while you walk it.

**Closing line.** You built every step you took.

**Why it beats 001 to 004.** 001 weight, 002 repair, 003 tension, 004 patience. 005 is the first MOTICLIP about making your own path, and the first with a rhythm you can hear: the hammer is the beat. The danger is constant (the drop never leaves the frame), so the valley is never dead air.

## Research that shapes it

- **How a plank bridge is really laid.** Two main ropes (or cables) anchored on both rims carry the deck; planks are laid across them one at a time and lashed or nailed to cross-pieces, the builder kneeling on the last finished plank and pushing the next one out. Hand ropes run above at waist height. He is tied on to a hand rope with a short line (any real high-work crew is). This is what the art shows, so nobody who has built anything can call it wrong.
- **Q'eswachaka** (Peru): the last Inca rope bridge, rebuilt by hand every June by Quechua communities from braided grass. A reminder that bridges were always made by the people who crossed them. Background research only; this bridge is timber and rope, not a copy of it.
- **Physics to get right** (the owner's list): boots land on planks that already exist, never on air; the deck sags and sways under his weight; gloved hands visibly close round rope, plank and hammer; nothing passes through anything.
- **Avoid:** Indiana Jones style rope-bridge clichés (bridge cut, swinging into the cliff), any film bridge, a glowing magic path appearing under his feet.

## World

A deep granite gorge filled with white mist at dawn, the far rim lost in it, a cold wind. Palette black rock, bone mist, gold only where low sun touches the far rim and the fresh timber. Unlike 004 (blue night snow) and 003 (storm ridge): grey-white, vertical, the drop always visible.

**Casting.** 003 brown-skinned, 002 East Asian, 004 a wolf. 005 is a broad man in his late thirties, light skin weathered red by wind, a close dark beard, a dark knit cap, a heavy waxed canvas coat, leather work gloves, a tool belt with a hammer and an iron nail pouch, a coil of rope over one shoulder, and a short safety line from his belt to the hand rope.

## After Gemini's concept review (rule 42)

Round 1 6.5 (CHANGE FIRST), round 2 8.0, round 3 8.5 with no open blocker (BUILD IT). Reports: `reviews/MOTICLIPS_005/`.

Locks: he builds away from camera; the low sun sits beyond the far rim (back-lights the mist in shots 1 to 4, lights the timber gold from behind camera in shot 5); safety line from the RIGHT hip D-ring to the right hand rope; coat and cap damp with mist; bridge from `blender/bridge_blender.py` (3 cm deck ropes, waist-high hand ropes, rough-sawn 2x8 planks, two nails a side, the same sag) in every shot.

| Slide | Picture | Line | Shot |
| --- | --- | --- | --- |
| 01 THE REACH | Low over the shoulder at his belt: both gloved hands push a fresh plank out over nothing; between his knees the sheer drop through the open ropes; ahead two bare ropes run into white void. | No way across. | 1 (0 to 1.5 s); ends with the plank still in his hands |
| 02 THE PLANK | Side-on: kneeling on the last plank, leaning out, booted knee braced on the rope; the new plank lies across the ropes (Blender), settling with one bounce. | So you make one. | 2 (1.5 to 4.5 s); opens on the knock |
| 03 THE NAIL | From behind his shoulder: the hammer head over a half-driven nail in the fresh plank, mist between the planks; grip mostly hidden. Three impact cuts with dust puffs. | Nail each board down. | 3 (4.5 to 7.5 s) |
| 04 THE WIND | Already crouched low, one arm braced up to the hand rope, the safety line taut; mist tearing past. Sway (Blender), shake, subtle coat flap. No far rim. | The wind tests every board. | 4 (7.5 to 10.5 s) |
| 05 THE FAR SIDE | From the far rim looking back for the first time: the whole bridge across the chasm (Blender plate), his boot stepping off the last plank onto rock, low gold sun on the timber, the safety line and double nails readable. | You built every step you took. | 5 (10.5 to 13.5 s) |
| End | Title 005 / NO OTHER SIDE as the mist closes in dark grey, never white (004 round 1: a white end card is a flash); then into shot 1 (loop). | | 13.56 to 16.36 s |

Final cuts sit on the music's pulse (`reel/audio.py`): 1.90, 4.70, 7.49, 10.76, 13.56; hammer blows 6.09, 6.56, 7.03. Shot 3 is built in code from the slide and its clean plate (`reel/hammer.py`). Lines: Astra 6.3, Dec 28.

Lines go through ChatGPT Astra 6.3 before the voice is made (AGENTS.md).

## Video shots (prompts go to the owner before anything is generated)

01 (the push) and 05 (the step onto rock) are short image-to-video shots on the free Wan lane; 02's plank move, 04's sway and 05's bridge plate come from Blender; 03 is impact cuts in code on the still.

## Progress (Dec 28, 2026)

Done: concept (Gemini 8.5, BUILD IT), five slides, voice, sound, hammer shot, cover, carousel, kits `034` and `035`. Open: four image-to-video clips (`ai/clips.json`; prompts shown to the owner, waiting for "go"), edit, gate, Gemini video review, owner approval.
