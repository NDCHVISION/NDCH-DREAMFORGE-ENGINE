# REALMS 001 · Abundance · look test

Same concept drawn in two engines so the owner can pick one before any video, storyboard or build.

**Concept (revised after review: more than one view).** A greenhouse workshop in cut paper, iron frame and rain-washed glass, worked by a bearded man in flannel and denim with a canvas apron and a spade. The bench is the home shot; the song moves through fifteen setups drawn from the lyrics, and no setup holds longer than about 20 s without a cut, a camera move or a visible change. Sunflowers grow from seed packet to a field. No money or luxury imagery: the "books" are a seed ledger and the abundance is what grows.

| # | Setup (sung words that call it) | Time (aligned) | What keeps it moving (built in the next step) |
|---|---|---|---|
| 1 | Home shot: the bench at dawn, rain on the glass ("Light on the glass…") | 0:00–0:32 | slow push-in; warm light breaks through at about 0:14 |
| 2 | Close-up: hands on the seed envelopes, one labelling the sunflower packet ("Seeds in paper envelopes…") | 0:32–0:41 | the pen writes |
| 3 | Close-up: the garden plan and the seed ledger ("Maps on the workbench, a ledger open wide") | 0:41–0:55 | the pen moves down the margin |
| 4 | At the glass door, hand on the latch ("Every window is a question") | 0:55–1:13 | the rain stops at 1:02 |
| 5 | Wide of the room, the glass turns gold ("This is abundance, an open room") | 1:13–1:45 | pan across the room; vents open on "open room"; the bell rings at 1:28 |
| 6 | A neighbour brings a drooping plant ("Someone's asking for what I know how to make") | 1:45–2:04 | the singer repots it |
| 7 | Close-up: the sowing hand, one row from seed to sunflower ("Patience is a compound") | 2:04–2:16 | seed falls; slow track along the row |
| 8 | Back at the glass door ("Every window is a question", second time) | 2:16–2:27 | taller sunflowers behind |
| 9 | Wide of the room, fuller: sunflowers open, the neighbour stays | 2:27–2:57 | pan the other way; the bell at 2:41 |
| 10 | Guitar and harp at rest by the glass, birds (instrumental) | 2:57–3:12 | the birds cross |
| 11 | The leather chair by the window ("Quiet now. What would I do with a free afternoon?") | 3:12–3:37 | slow push-in; the light warms at "Save a little for the winter" (3:28) |
| 12 | The door swinging open onto a sunflower field ("Open the door") | 3:37–3:42 | the door swings |
| 13 | Everything in bloom, the field through the open door (final chorus, key change) | 3:42–4:24 | pan to the door, then push out into the field from 4:03 |
| 14 | Close-up: seeds in two open hands ("Seeds in my hands, light on the glass") | 4:24–4:46 | slow push-in; seeds settle |
| 15 | One sunflower on the bench in full light; fades back to the dawn glass for the loop | 4:46–4:58 | the loop fade |

Times are from the word-level alignment of the master (`mv/timing.json`, every sung word has a start and end), not estimates. Look-test frames, rendered from `mv/animate/` (contact sheet: `contact_sheet_v2.jpg`, made with `contact_sheet_v2.py`; full-size stills are in the project files, `realms/001_abundance_look/animate_v2_*`):

| Moment | Caption (sung words) | Time (aligned) |
|---|---|---|
| Intro | Light on the glass... | 0:02 |
| Close-up (new) | Seeds in paper envelopes, each one labeled by hand. | 0:35.9 |
| Chorus 1 | This is abundance, an open room, | 1:12.6 |
| Bridge (new) | Save a little for the winter, | 3:27.9 |
| Final chorus | I keep the books and I ring the bell. | 3:58.4 |

- `animate/`: the first look-test piece (v1). The storyboard-v2 build, with the fifteen setups and the masculine pass, is `../animate/`. Both are piece source for the animate engine (cut paper). Build and still with the skill's `tools/build.mjs` and `tools/still.mjs` (see `.claude/skills/ANIMATION_SKILLS.md`).
- `anidoodle/abundance.ts`: the folk-tale gouache film for anidoodle's `canvas-core`. Stills only, and not the picked engine. Videos are delivered at 24 or 30 fps only, with beats timed in seconds; anidoodle's frames-per-beat grid would need 23 or 46 fps at 92 BPM, so it isn't used for a REALMS video.
- `overlay.py`: draws the NDCH caption (Cormorant Garamond Bold 88 px, cream #F5F2EB, soft dark pool and shadow, bottom 15%) and the flat cream mark, the same for both engines, and prints the measured caption contrast.
- `contact_sheet.py`: builds the side-by-side sheet.

Stills are not committed; they are in the project files (`realms/001_abundance_look/`).
