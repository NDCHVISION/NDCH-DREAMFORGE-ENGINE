# REALMS 001 · ABUNDANCE: the CIRCUIT cut (shot plan)

Scene: `freq/circuit/realms_001.html`. Every time here is measured: the song map (`songmap.json`) for beats and downbeats,
`timing.json` for every sung line. Shots change on downbeats, two to four bars apart.

This replaces nothing yet. The approved storybook cut (the v2 render, posting Wed Dec 9) stays as release one. This is
the series' new standard, built the way 002B is built: reference research, the CIRCUIT code engine, no generation spend.

**Story: abundance is built, not handed over.** The lyrics carry it: "Morning finds the greenhouse door unlatched",
"I used to count what I lacked in the dark", "I make my value, I tend it well", "I have enough to begin, and I'm building
more", "Open the door". Before dawn, in the rain, a man walks a valley track with a hand lantern to a dark, empty
glasshouse. He opens it, reads the ledger, lights it, climbs to the dome gallery and rings the bell as the sun breaks
through the glass. He builds a new wing by hand while the seasons compound. He keeps a night vigil at the great east
doors, and at "Open the door" he throws them open at sunrise onto a valley that has turned to sunflower fields. He rings
the field bell, sows the next row, and the film ends at dusk with the glasshouse glowing.

NDCH rules held: the figure is a grounded, ink-black silhouette with a gold rim (no face, no soft poses, no dancing);
every move has a purpose (walking a track, pushing a door, climbing, carrying glass, pulling a bell rope, opening doors).

## References (research, Dec 7)

- **The glasshouse:** the Palm House at Kew (Burton and Turner, 1844–48). Curved wrought-iron ribs about 3.8 m apart
  on granite footings, a hull-like silhouette, a taller central dome for the palms, and an iron spiral stair to a gallery
  round the dome. Here: a 36 m hall with ribs every 2.4 m, a central dome 11 m high with a cupola, a spiral stair to a
  gallery ring, a glazed west gable with the door he comes in by, and great double doors on the east end, facing sunrise.
- **The look:** anime background practice. Warm gold key light against cool violet shadow, cel-shaded with ink lines,
  volumetric shafts through glass, motes in the light, rain beads on the panes before dawn.

## The world (all code)

- **Valley.** Low hills, a ridge to the east the sun rises over, hedgerow trees, a farm track from the cottage he leaves
  in the west. The fields are fallow brown before dawn, go green through verse 2 and chorus 2, and are full sunflower
  fields (about 7,000 instanced flowers) when the doors open.
- **Glasshouse.** Ribs, glass with a rain-bead shader, beds down both sides of the aisle, a workbench with seed
  envelopes and the ledger, hanging lamps that light as he passes, the dome, the stair, the gallery, a bell in the
  cupola rung by a rope at the stair head.
- **New wing.** Built north of the hall in verse 2: one rib per bar, then the glazing pane by pane.
- **Growth.** Seedlings sprout on the beats from "time to bloom" (1:17.7); sunflowers stand in the beds by chorus 2.
- **Time of day.** Pre-dawn rain → sunrise through the dome on the chorus 1 downbeat (1:13.9) → a compounding
  time-lapse (2:09.8–2:17.8) → noon → afternoon → a whole night passing during the bridge (stars wheel) → the next
  sunrise exactly in the east doorway at "Open the door" (3:36.85) → a fast day to dusk in the outro.
- **Birds** burst from the trees each time the bell rings (1:28.5, 2:41.2, 3:58.4).

## The cut

Transitions: `fade` from black, `cont` (one camera move carries over), `wipe` (a sun glint sweeps the frame), `flash`
(a glint off the glass), `dip` (through dark), `flare` (the sunrise bursts). No default cuts.

| # | Shot | Starts | Into | What happens |
| ---: | --- | --- | --- | --- |
| 1 | glass_rain | 0:00 | fade | Rain beads on the west gable glass; far down the track a lantern moves ("Light on the glass…") |
| 2 | valley_wide | 0:07.3 | dip | High over the dark valley in the rain; the glasshouse black on its rise, one lantern on the track |
| 3 | track_follow | 0:15.5 | dip | Behind him on the track, lantern swinging, rain |
| 4 | track_side | 0:23.6 | cont | Alongside; the glasshouse grows ahead of him |
| 5 | door | 0:31.4 | wipe | He pushes the west door; it swings open on "unlatched" |
| 6 | bench | 0:36.7 | cont | Over his shoulder: the lantern set down, seed envelopes, the ledger opens ("a ledger open wide") |
| 7 | ledger | 0:44.7 | flash | Top-down on the open ledger in lantern light |
| 8 | aisle_dark | 0:50.0 | dip | Down the dark aisle: empty beds ("what I lacked in the dark") |
| 9 | lamps | 0:55.3 | cont | Tracking alongside as the lamps come on behind him; grey dawn on the roof ("the light that it lets in") |
| 10 | dome_up | 1:01.6 | wipe | Low, up into the dome ribs; he starts up the stair ("Every window is a question") |
| 11 | stair | 1:08.6 | cont | Orbiting the stair as he climbs |
| 12 | sunrise | 1:13.9 | flare | Behind him at the gallery rail: the sun breaks the ridge, shafts flood the hall |
| 13 | sprout | 1:19.2 | flash | Low across the beds: seedlings rise on the beat ("time to bloom") |
| 14 | bell | 1:24.6 | cont | At the stair head he takes the rope; the bell swings on "ring the bell" |
| 15 | birds | 1:31.2 | flash | Outside: birds burst from the trees, the glass catches the sun |
| 16 | morning_crane | 1:37.9 | cont | Crane up over the glasshouse ("Wide as the morning… building more") |
| 17 | descend | 1:45.8 | dip | He comes down the stair and walks the aisle through the sprouts |
| 18 | carry | 1:53.8 | wipe | Outside the north side: he carries a pane from the stack to the new frame |
| 19 | frame_rise | 2:00.7 | cont | Low: ribs rising on the downbeats against the morning sky |
| 20 | compound | 2:10.6 | flash | Locked wide while the sun arcs fast: shadows swing, the wing glazes, plants climb ("Patience is a compound") |
| 21 | climb2 | 2:17.8 | dip | Back in and up the stair through waist-high plants |
| 22 | noon | 2:27.0 | wipe | From the gallery over the hall: sunflowers stand in the beds (the `_cut3m` opens here) |
| 23 | flowers_low | 2:33.8 | cont | Low among the stalks, looking up through the glass |
| 24 | bell2 | 2:39.2 | flash | From below in the dome: the bell swings on "ring the bell" |
| 25 | aerial | 2:44.5 | cont | Outside and high: hall, new wing, greening terraces, birds wheeling |
| 26 | aisle_walk | 2:52.5 | dip | Ahead of him down the aisle through tall flowers |
| 27 | break_light | 3:00.6 | wipe | Afternoon shafts slide along the aisle; motes; he walks east |
| 28 | vigil | 3:08.6 | dip | Behind him at the east doors as the light goes amber ("Quiet now") |
| 29 | night | 3:19.3 | cont | Outside looking in through the door glass: the night passes, stars wheel, the lamps hold |
| 30 | predawn | 3:27.4 | flash | Side-on to him at the doors in the blue before sunrise |
| 31 | doors | 3:35.6 | cont | From the field: the doors swing open on "Open the door" into sunrise |
| 32 | reveal | 3:42.2 | flare | Over his shoulder: the valley has turned to sunflowers; crane up (the `_hook` opens here) |
| 33 | field_walk | 3:49.0 | cont | Tracking alongside on the field path among the flowers |
| 34 | field_bell | 3:54.4 | flash | He swings the field bell on "ring the bell"; birds burst |
| 35 | crane_high | 3:59.7 | cont | A long crane out over the whole valley ("Wide as the morning… building more") |
| 36 | through_flowers | 4:10.5 | wipe | Low, flower heads passing; he walks back towards the glasshouse |
| 37 | sow | 4:23.7 | dip | Seeds fall from his hand into the furrow ("Seeds in my hands… today I plant") |
| 38 | dusk_return | 4:32.2 | cont | Wide as the day runs to dusk; the glasshouse lights up gold |
| 39 | doorway | 4:43.1 | flash | Him in the open east doorway against the lit hall ("Open the door…") |
| 40 | glass_end | 4:51.0 | cont | Push into the glass, gold light in the beads ("Abundance."); loops to shot 1 |

Reel cuts follow `realm.json`: `_cut3m` opens on chorus 2's wipe (2:27.03), `_hook` on the reveal (3:42.2), `_short`
in the bridge (3:30.36).

## Hero

The keeper is **Alex** (Mixamo Ch18, black jacket and peaked cap), the same man as 002B, so REALMS keeps one protagonist.
`keeper.glb` (a copy of `keeper_idle.glb`) and `keeper_<move>.glb` are made with `bind.mjs` and kept out of git; Mixamo
files may not be redistributed. Without them the three.js Soldier stands in and the missing moves fall back to idle.

Export each move from Mixamo "Without Skin", 30 fps, In Place where offered, then
`node bind.mjs <out> Alex.fbx anim_keeper_<move>.fbx ...`.

| move | Mixamo clip | where he does it |
|---|---|---|
| walk | Walking (5) | the track, the aisles, the gallery, the field path |
| push | Opening Door Inwards | the west door at first light |
| hold | Holding Idle | at the bench over the ledger; waiting at the bell rope |
| climb | Ascending Stairs | the spiral stair, twice |
| descend | Descending Stairs (In Place) | down the stair after the first bell |
| look | Unarmed Idle Looking Ver. 1 | the gallery, the east doors, the vigil, the doorway |
| pull | Pulling Lever | the cupola bell rope (twice) and the field bell |
| carry | Holding Walk (In Place) | panes from the stack to the new wing's frame |
| plant | Plant Tree | the sapling into the pot by the east doors |
| brace | Pushing | throwing the east doors open |
| barrow | Wheelbarrow Walk (In Place) | the barrow of flower heads down the field path (barrow built in code) |
| sow | Dig And Plant Seeds | kneeling at the furrow's end |
| idle | Breathing Idle | rest pose and blends |
| work | Working On Device | bound but unused (it crouches; the bench reads better standing) |

How he moves, so he never slides or walks through the set:
- Walk, carry and barrow cycles run on distance travelled (one stride per cycle), not on clock time.
- On the stair one tread is half a climb or descend cycle; the treads (26, 0.21 m) match the clips' 0.22 m rise.
- Push, brace, climb, descend, pull, sow, plant and work have the hips' drift removed; code places him.
- Time is cut only at dips and wipes (gallery to stair foot, stair to wing, wing to stair, gallery to aisle, furrow to
  the track home), never in plain view.
- `window.PROBE()` traces his hips through the whole song against the beds, bench, stair, gallery ring and rail, glass,
  doors, the wing, the pot, the bell frame, the barrow, trees and the cottage; `window.SPEEDS()` lists any stretch faster
  than a walk. Both are clean in this cut (no hits; the only fast samples are the cuts themselves).
