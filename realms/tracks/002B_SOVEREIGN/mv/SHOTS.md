# REALMS 002B · SOVEREIGN: the storm cut (shot plan)

Scene: `freq/circuit/realms_002B.html`. All times are measured: the song map (`songmap.json`) for the beats and
`sections.json` for where each sung section starts. The lens turns once every 16 measured beats, so a beam passes on
every bar.

**Story: the keeper holds the light through a storm.** The lyrics carry it: "Let the waters rise and fall, I can stand
and feel it all", "I am steady". He walks through the woods with a hand lantern, along the headland's cliff path, and up
the spiral stair. He keeps the lamp through the storm while a ship fights its way in. At the storm's peak the lamp
falters (6:32.6, the approved breath-down). It surges back on the final chorus (6:37.6) as the storm breaks, the moon
comes out, and the ship rounds the point through the beam.

Replaces the first full-song cut (#387). The owner found it static and empty: long holds, a figure who only stood or
walked, and a world where nothing happened.

## The world (all code, no generation spend)

- **The headland.** A land spine runs from the point inland. Cliffs drop to the sea, and a low compound at the tower has
  a whitewashed wall, the keeper's cottage with warm windows, and chimney smoke bent by the wind. The geography follows
  real headland lighthouses: Lynmouth Foreland (a path cut along the side of the headland, dropping to the tower on the
  point), and Bull Point and St Anthony Head (a wooded climb, then stone steps).
- **The path.** Woods, then the cliff path with fence posts on the drop side, then the compound gate, the steps and the
  tower door.
- **The woods.** About 1,400 instanced pines that sway harder as the wind rises.
- **The tower.** Hollow, with a spiral stair (58 steps, two turns), slit windows that flash with the lightning, and a
  hatch into the lamp room. The lantern has a gallery door and the clockwork that turns the lens.
- **The storm arc.** Storm level runs from 0.04 (calm) through 0.5 (chorus 1) and 0.92 (chorus 2) to 1.0 (bridge), then
  breaks to 0.28 within a second of 6:37.6. It drives:
  - the swell height and foam;
  - rain (camera-relative streaks slanted by the wind, kept out of the tower and the lantern, faded near the lens and
    more on long lenses);
  - spray bursting up the cliff foot on the beat;
  - the cloud ceiling, fog density and tree sway.
- **Lightning.** 39 strikes: on downbeats where the storm is up, plus scripted strikes that motivate cuts. Bolts are
  midpoint-displaced and branched. Each strike lights the clouds near the bolt, the sea, the rain, the slit windows and
  his silhouette.
- **The beam.** Four spotlights ride the beams, so the light really sweeps the land, the woods and the ship. They start
  outside the gallery, so the lamp room is never flooded.
- **The ship.** A small steamer with navigation lights and lit portholes. It rides the same swell the sea draws, lights
  up when the beam crosses it, closes in through the song, and rounds the point at the end.
- **Gulls in the calm, and a moon** when the storm breaks.

## The cut (38 shots)

| # | Shot | Starts | Into it | What happens |
| --- | --- | --- | --- | --- |
| 1 | sea_approach | 0:00 | fade up | In over the calm night sea: the headland and its light |
| 2 | woods_front | 0:21.8 | beam wipe | Him walking toward us through the pines, the lantern lighting the ground |
| 3 | woods_side | 0:33.0 | flash | Tracking beside him, trunks passing in the foreground |
| 4 | woods_rise | 0:40.3 | continuous | Crane up through the canopy: the lighthouse ahead |
| 5 | emerge_wide | 0:47.6 (first line) | beam wipe | He comes out of the treeline onto the headland |
| 6 | headland_follow | 0:59.9 | continuous | Over his shoulder along the path to the light |
| 7 | cliff_low | 1:14.7 | beam wipe | From the cliff lip, up at him against the sky |
| 8 | cliff_drone | 1:26.8 | continuous | Out over the sea alongside: him small on the path, surf below |
| 9 | gate | 1:39.0 | flash | In the compound, looking back up the path as he arrives |
| 10 | door | 1:44.0 | continuous | Up the steps; the door opens on warm light |
| 11 | stair_up | 1:50.3 | dip | Straight up the spiral; his lantern climbs it |
| 12 | stair_follow | 1:56.5 | lightning | Behind him on the stair; a slit window flashes |
| 13 | hatch | 2:02.9 (chorus) | beam wipe | He rises through the hatch into the gold, on the downbeat |
| 14 | gallery_out | 2:11.0 | continuous | Out on the gallery: rain starts, the beams sweep over him |
| 15 | gallery_wide | 2:23.2 | beam wipe | High and wide over the gallery in the rain |
| 16 | gallery_close | 2:32.0 | flash | Close, in profile at the rail |
| 17 | storm_aerial | 2:41.9 | continuous | Instrumental: crane up and away; first big strike at 2:48.1 |
| 18 | ship_far | 3:00.0 | lightning | Long lens: a ship out in the swell |
| 19 | crank | 3:18.6 | dip | Inside: he winds the clockwork |
| 20 | reflection | 3:31.1 | flash | From the gallery, in through the rain-lashed glass |
| 21 | window_watch | 3:43.3 | continuous | Over his shoulder: the ship out there in it |
| 22 | lens_close | 3:55.7 | flash | The lens turning, him beyond it |
| 23 | to_door | 4:07.7 | continuous | He forces the gallery door open into the wind |
| 24 | gallery_brace | 4:20.3 (chorus 2) | beam wipe | Outside the rail: him braced, the lit lens behind. **`_cut3m` opens here.** |
| 25 | wave_hit | 4:32.7 | lightning | Low under the gallery: the sea climbs the cliff behind him |
| 26 | ship_beam | 4:45.1 | continuous | Behind him: the beam finds the ship every bar |
| 27 | gallery_top | 4:57.5 | flash | Straight down on him at the rail |
| 28 | storm_peak | 5:04.9 | continuous | Wide in the worst of it |
| 29 | lens_keeper | 5:12.1 (bridge) | beam wipe | Low behind him at the lens |
| 30 | prism | 5:23.0 | flash | Through the lens rings, him beyond |
| 31 | storm_inside | 5:36.0 | lightning | Past the lens: him against the storm in the glass |
| 32 | ship_close | 5:48.4 | lightning | Down on the water with the ship, the light on the headland behind it |
| 33 | keeper_low | 6:00.7 | dip | Low behind him at the lens. **`_short` opens in this shot (6:05.2).** |
| 34 | pullback | 6:13.1 | continuous | Out through the glass into the approved shot A |
| 35 | walk_round | 6:25.3 | continuous | Approved shot A: from the gallery, him walking round the lens to the window |
| 36 | falter | 6:32.6 | lightning | The storm's peak: the lamp falters, and he winds it back |
| 37 | surge | 6:37.6 (final chorus) | re-entry flare | The storm breaks, the moon comes out, the ship rounds the point; crane up and out |
| end | end_hold | 6:49.9 | continuous | Settles wide on the whole headland, then holds still from 7:01.1 to the end (7:04.76) |

**Transitions** (none are default cuts):
- **Continuous:** one camera move carries over. Rig changes blend the view direction over 2–2.5 s.
- **Beam wipe:** a beam crosses the lens. The grade lifts the light already in the frame.
- **Flash:** the same at 45%.
- **Dip:** through dark.
- **Lightning:** the frame goes white-violet for a frame or two on a scripted strike, and the world flashes with it.
- **Re-entry flare:** the approved one, on the final chorus.

## The keeper and his moves

`heroDay(t)` sets where he is and what he does at every moment, independent of the camera, so he stays continuous
across cuts:
- walking the path at 1.5 m/s, arriving at the door at 1:44;
- through the door and up the stair, rising through the hatch at 2:02.6;
- out to the rail (chorus 1), back in to wind the clockwork (verse 2), watching the ship from the window;
- forcing the door and bracing at the rail (chorus 2);
- at the lens (bridge), then shot A's approved walk;
- winding the lamp back at its falter, then out to the rail as the storm breaks.

He carries the hand lantern from the woods to the lamp room.

**Character.** Alex (Mixamo), in a black jacket and peaked cap, no hood, chosen by the owner on 2026-12-07. The scene loads
`keeper.glb`, plus `keeper_<move>.glb` for walk, walk_wind, climb, push, pushout, brace, crank, grip and look. These are
converted with `bind.mjs` and kept out of git, like every Mixamo file. `DUET_ORDERS.md` lists the Mixamo animation
behind each move. A missing move falls back to walk or idle; with no keeper files at all, the Soldier stand-in loads.

- **Scale:** Mixamo rigs come in centimetres, so any hero is scaled to 1.80 m.
- **Root travel:** push, brace, climb and crank have their hips' first-to-last drift removed, so he stays where
  `heroDay` puts him. The outward push (`pushout`, chorus 2) keeps its own steps: he starts it at r 1.55, meets the
  door as it swings, walks through, and the rail walk starts where the clip leaves him (`push2End`).
- **Framing:** shots aim at his hips (`heroBody`, `heroHead`), not his root. The clockwork shots (`crank`, `falter`)
  are wide enough to hold him kneeling.

## Production pass (2026-12-07)

- **Ink lines.** A depth and view-normal prepass feeds a Sobel-style line pass (the Moebius and manga-rendering method):
  creases and overlaps an animator would ink (stair treads, door frames, gallery and roof edges, rocks, ridgelines),
  on top of the hull outlines. Line weight scales with frame height, lines fade with distance, and open sky, water,
  rain, beams and glass are left out. FXAA runs last.
- **Motion on ones.** The figure animates every frame (it was on twos).
- **No snaps.** `heroDayBlend` crossfades poses over 0.4 s at every change of move, and eases his facing and footing
  over 0.8 s, except where the change lands on a camera cut. Routes turn into corners instead of snapping, the
  woods path spreads ground steps over 1.8 m, and routes settle into idle with an eased weight.
  Check: every bone's frame-to-frame jump at 24 fps; nothing over 0.3 m inside a shot.
- **Lens shot (3:55.7–4:07.7)** is now over his shoulder from his side of the lens, with the ship beyond.
- **Beam rain** is thin tapered streaks (it was hard 2 m blocks).

## Render

Preview (review only): 540×960 at 8 fps, 0.18 s a frame on two cores, about 7 minutes for the whole song. The plates
come after review, as in `realm.json`.
