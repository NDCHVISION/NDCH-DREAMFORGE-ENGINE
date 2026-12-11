# REALMS 003 · INFINITE MIND: story and shots

Photoreal THE CIRCUIT (the same engine and look as the photoreal 001). Scene: `freq/circuit/realms_003.src.html`, built into `realms_003.html` by `run/build_scene.py`. It is gated by `qc_circuit.mjs` (Q1 to Q6 PASS) and rendered on the owner's PC with `freq/circuit/pc_render` (`RUN_RENDER.bat` renders 001, then 003).

## The idea

Curiosity as work done with the hands. Before dawn a man walks to an old stone observatory library and finds its door open ("A door I never noticed / Was open all along"). Inside he pulls a book, opens his ledger and joins two brass pieces at the table, and a spark runs through them. He climbs the stair round the telescope pier and turns the dome wheel, and the shutter opens on the sunrise ("Every answer opens a sky"). He draws orbits in chalk on a window and builds an orrery on the workshop table ring by ring, until it turns. Days pass ("Once tomorrow, once next week"). For the final chorus the dome is wide open on the galaxy. At dawn he writes the last lines in the ledger and walks out the door ("Then go use it"). One page turns in the draught.

He always moves with purpose: walking, climbing, cranking, building, writing. There is no dancing and no soft posing (the brand rule).

## The set

References: Radcliffe Camera and Trinity Long Room (stacks, galleries); the Mount Wilson 60-inch and Yerkes domes (slit shutter, pier, crank).

- **Rotunda.** A stone drum under a copper dome with verdigris, standing seams and a slit. An up-and-over shutter retracts from the base over the top. The dome turns on its ring: the slit faces east at sunrise, south at noon, and round to the galaxy at night.
- **Telescope and stair.** A brass and white refractor on an equatorial fork sits atop the central stone pier, and a spiral stair winds round the pier.
- **Gallery and wheel.** A gallery ring runs under the dome. The dome wheel stands on an iron pedestal on the landing deck.
- **Library nave (west).** Oak bookcases (about 4,300 books) and the reading table with the green lamp, the ledger and a lens.
- **Workshop nave (east).** The low south window he draws on, the orrery table and a crate of brass rings.
- **Both naves.** Stone walls with arched windows, a timber barrel vault, slate outside, and brass pendant lamps.
- **Floors.** Oak boards in the naves; in the rotunda, slate flags with a brass compass rose.
- **Outside.** The valley, the track and the cottage from 001's world, with no crops. Trees are kept clear of the exterior camera lines.

## Wardrobe and the final chorus (pass 2, 2026-12-10)

- **The keeper, dressed for this realm.** He is the same man as 001, now without the cap. His hair is a Caesar with a low fade and 360 waves: a short even crop on top with a straight line-up and squared temples, fading to skin above the ears and at the nape. The waves come from the owner's ChatGPT hair swatch (`ref/keeper3_waves_disc.png`), projected onto the scalp; the hair has its own matte roughness map (`keeper3_rough.png`). He wears a deep navy knit over a cream collar, charcoal trousers and dark brown boots. The look comes from `run/keeper3_look.py`, which writes `keeper3_look.png` and `keeper3_hide.json` (both git-ignored, because they are derived from Mixamo's texture and mesh).
- **The stars find each other.** At the final chorus, a thread of stars climbs the sky beyond the slit and closes into a ring, one segment on each downbeat ("I follow the thread", "the pieces find each other"). The stars are joined by a luminous thread of beads, and one meteor crosses on "opens a sky". The dome turns to that side of the sky during the build, so the thread is seen both up the slit from inside and above the dome from outside.

## Light and time

The hours are keyed to the song (`HOURS`):

| Song section | Time of day |
| --- | --- |
| Intro | Pre-dawn |
| First chorus | Sunrise as the shutter opens (66.4 to 70.2 s) |
| Verse 2 and chorus 2 | Morning, then noon (light comes down the slit and through the windows) |
| Break | Afternoon to dusk |
| Bridge | Night, by the desk lamp |
| 180.2 to 184 s | Two days run past |
| Final chorus | Midnight, with stars and the Milky Way |
| Outro | Dawn |

## Shots (song time, seconds)

| # | Shot | Time | Into | What |
| --- | --- | --- | --- | --- |
| 1 | stars_dome | 0 to 6.2 | fade | The dome against the last stars |
| 2 | track_follow | 6.2 to 10.4 | dip | Behind him and his lantern on the track |
| 3 | track_side | 10.4 to 14.2 | cont | Alongside him to the west door |
| 4 | door | 14.2 to 17.6 | wipe | From inside: the door swings in ("A door I never noticed") |
| 5 | stacks | 17.6 to 26.5 | cont | The lamps come on; he takes a book off the shelf |
| 6 | margin | 26.5 to 30.2 | flash | Along the spines, a lamp beyond ("Every margin has a light") |
| 7 | table | 30.2 to 37.5 | cont | At the reading table; the ledger opens |
| 8 | ledger | 37.5 to 41.6 | flash | The page from above ("the next right question") |
| 9 | pieces | 41.6 to 48.8 | dip | Across the table: two pieces brought together; the spark at 44.0 |
| 10 | nave_run | 48.8 to 55.2 | wipe | Down the nave into the rotunda |
| 11 | stair | 55.2 to 64.4 | cont | Orbiting the stair as he climbs |
| 12 | crank | 64.4 to 67.4 | dip | The dome wheel |
| 13 | sky_opens | 67.4 to 73.0 | flare | Up the slit as the shutter opens on the dawn (a reveal) |
| 14 | gallery_look | 73.0 to 81.7 | cont | Behind him at the rail: telescope and slit |
| 15 | dome_exterior | 81.7 to 83.6 | wipe | The dome from outside, slit open, birds |
| 16 | descend | 83.6 to 88.6 | dip | Down the stair |
| 17 | to_window | 88.6 to 93.6 | cont | Across the workshop nave |
| 18 | sketch_out | 93.6 to 97.0 | wipe | From outside through the glass: chalk orbits over him (a reveal) |
| 19 | sketch_in | 97.0 to 99.6 | flash | Over the chalk |
| 20 | rings | 99.6 to 109.0 | dip | Across the orrery table, ring by ring ("rebuild it, row by row") |
| 21 | spark2 | 109.0 to 113.6 | flash | The second spark (110.4) |
| 22 | around | 113.6 to 121.3 | cont | Orbit as the orrery starts to turn ("Old becomes new") |
| 23 | orrery_hero | 121.3 to 124.4 | flare | Chorus hit: the turning orrery with him behind it |
| 24 | to_stair2 | 124.4 to 129.6 | wipe | Back through the rotunda |
| 25 | climb2 | 129.6 to 133.6 | cont | The stair again |
| 26 | dome_turn | 133.6 to 137.6 | wipe | The dome turns and a shaft sweeps down ("Every answer opens a sky"; a reveal) |
| 27 | noon | 137.6 to 152.4 | dip | Behind him at the rail at noon |
| 28 | aerial | 152.4 to 157.0 | wipe | Afternoon to dusk from above |
| 29 | dusk_nave | 157.0 to 162.0 | dip | The nave at dusk, back to the table |
| 30 | lens | 162.0 to 170.0 | dip | "Hold one thing in the light": the lens raised to the lamp |
| 31 | lamp_wide | 170.0 to 176.2 | cont | The dark library, one pool of lamplight |
| 32 | write | 176.2 to 180.2 | flash | Ink on the page |
| 33 to 35 | days_w, days_o, days_t | 180.2 to 184.0 | flash | Window, orrery, table, with the days running past outside |
| 36 | night_table | 184.0 to 186.4 | cont | At the table |
| 37 | to_stair3 | 186.4 to 191.2 | wipe | Into the rotunda at night |
| 38 | climb3 | 191.2 to 199.6 | cont | "One more question, one more door": up into the dark dome |
| 39 | crank2 | 199.6 to 204.5 | dip | The wheel again |
| 40 | stars | 204.5 to 210.0 | flare | Final chorus: the slit full of stars (a reveal) |
| 41 | gallery_stars | 210.0 to 219.5 | cont | Behind him under the stars |
| 42 | exterior_night | 219.5 to 226.0 | wipe | Outside: the slit glowing under the galaxy |
| 43 | gallery4 | 226.0 to 234.9 | dip | Him at the rail |
| 44 | descend3 | 234.9 to 237.4 | dip | Down |
| 45 | write2 | 237.4 to 244.2 | dip | "Write it down, explain it out loud" |
| 46 | leave | 244.2 to 250.0 | cont | Through the nave to the door |
| 47 | door_out | 250.0 to 256.0 | wipe | "Then go use it": out onto the track at dawn |
| 48 | walk_away | 256.0 to 262.4 | cont | Behind him down the track |
| 49 | page | 262.4 to 266.0 | dip | One page turns on the table |
| 50 | end_wide | 266.0 to 277.2 | dip | The valley at dawn; the last vibraphone note fades to black |

Wherever he is moved (onto the stair at 83.6, 152.4 and 234.9; to the table at 237.4; the three day beats), a cut covers it, so Q4 never sees a jump in plain view.

## Hands

The `hold` clip gives a standing pose. Two-bone arm IK (`HANDWORK` in `heroDay`) then puts his hands on the work:

- both hands together over the table (the pieces);
- one hand writing while the other holds the page;
- one hand reaching into the orrery as each ring is seated;
- the chalk hand drawing loops on the glass;
- the lens raised in front of his eye.

## Review tools

- `?cam=x,y,z,lx,ly,lz,fov` renders any frame from a fixed viewpoint.
- `window.CLIP3(t0, t1)` lists limb, camera and view-blocked contacts.
- `window.STAIRFIT(mv, ta, tb)` fits the stair clip phase.

## Status (2026-12-09)

- **Gate:** `qc/realms_003.qc.json` PASS.
- **Review:** first storyboard sent to the owner.
- **Render:** the full render runs on the owner's PC after 001.
- **Still to do:**
  - release QC;
  - the Short, cut3m and hook cuts;
  - covers (horizontal and vertical, ChatGPT 9.3+, NDCH logo);
  - the post kit for Wed Dec 30.
