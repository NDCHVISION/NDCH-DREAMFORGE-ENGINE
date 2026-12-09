# REALMS 001 · Look 3: photoreal, in-house (Dec 7)

The owner asked for "real... like I'm in the movie, live action" and chose the photoreal in-house route over paid AI video.
Real grip and physics go in whatever the look. `?look=anime` still gives look passes 1–2 (ANIME_LOOK.md).

## Rendering
- **Materials:** physically based throughout (MeshStandardMaterial, ACES). Each surface has its own roughness and metalness.
  - Painted wrought iron, with a worn roughness map.
  - Oak with a grain map.
  - Cast bronze, with a patina map: verdigris runs and a polished lip.
  - Hemp rope.
  - A green painted-steel barrow.
  - Brick, terracotta and soil.
- **Light from the sky:** the painted sky is turned into an environment map (PMREM) once per song-second. Reflections and fill therefore come from the sky the camera sees.
- **Shadows:** soft PCF at 4096 px. The frustum stays tight on the glasshouse, or on him when he is in the field.
- **Post-processing:**
  - Ground-truth ambient occlusion (GTAOPass).
  - Depth of field that pulls focus on his head: shallow up close, nearly none on wide shots.
  - 4× MSAA.
  - Highlight-only bloom.
  - A filmic grade: gentle S-curve, warm highlights, cool deep shadows.
  - Light lens fringing at the edges and 24 fps film grain.
- **Ground:**
  - Grass and soil detail at four scales, sun-bleached blades and a bump-mapped surface.
  - The far sunflower fields carry flower heads in the shader.
- **Trees:** a trunk under a dozen noise-displaced leaf masses, darker inside the crown, with leaf-scale albedo and normal breakup.
- **Keeper:** natural fabrics: weathered rust-brown canvas jacket, worn olive drab trousers. Skin and cloth keep the texture's full detail. The anime rim is mostly off.

## Bells (real castings)
- The profile is that of an English ring bell: crown, shoulder, waist, flare, sound bow and lip, with thickness and three cast lettering bands.
- Each bell hangs from an oak headstock on iron gudgeons. A spoked rope wheel turns with the bell.
- An iron clapper hangs on its own pivot with a flight.
- The dome bell has a 0.46 m lip radius, the field bell 0.38 m.

## Grip and physics
- **Bell ropes:**
  - Each rope is a twisted-hemp tube with a red, cream and blue striped wool sally. It is rebuilt every frame from the wheel's rim to his hands, with the tail hanging and swaying below.
  - While he grips, the rope ties the bell to his hands: bell angle = gain × (rope-top height − hand height).
  - At release the bell swings free as a damped pendulum, starting from the angle and speed it had when he let go. That release state is measured from his own animation when the scene loads.
  - The clapper trails the bell by 0.16 s and stops against the bell's sides.
- **Barrow:**
  - It is built around its axle. The wheel stays on the ground and the handle ends sit in his palms.
  - Pitch and reach are solved each frame from his hand height.
  - The wheel rolls by the distance he has walked.
  - Parked, it rests on its legs.
- **Doors:** the west leaf opens as far as his pushing hand has gone. The east pair each follow one of his palms.
- **Glass pane:** it sits between his palms, square to the line between them.

## Limits
This is the most real a real-time engine running on CPU WebGL can look: a high-end game cinematic, not filmed footage. To look truly filmed, it would take the paid route: these frames as the motion and composition guide for a video model. That route needs the owner's approval and a review of every prompt first.

Cost: 2.3 s a frame at 540×960 on the 2-core render box, roughly 10× pass 2. On the owner's GPU machine it will be far faster.

## Physics pass (Dec 8, from the owner's review)
| What the owner saw | Cause | Fix |
| --- | --- | --- |
| Walking through the door | The doorway hole in each gable reached below the outline's bottom edge, so the triangulator dropped it. Both doorways were glazed shut. | The doorway is now notched out of the gable outline. |
| Walking through metal at the dome | The dome's glass, ribs, rings and plinth ran unbroken across both aisles where the hall meets the dome. | Everything of the dome inside the hall's cross-section is cut away (`cutHall`). |
| Walking through the stairs | Planted feet sat 0.1–0.2 m inside the treads, and he stepped from the floor onto tread 0 in one frame. | Clip phase and height fitted to the treads (`STAIRFIT`). Climbing starts from the floor. Two-bone leg IK lifts any foot sunk into floor, tread, deck or land, and on the stair lowers a floating planted foot onto its tread. |
| Gallery: head and arms in the dome and rail | He walked too far out, where the dome closes in overhead. | The deck is widened inward and the rail moved in with it. He walks the middle, with about 0.35 m of headroom. |
| Ledger opening through the desk | The cover rotated downward. | The cover now opens up and over the spine onto a left-hand page block. |
| Rope stiff | A straight tube. | The rope now has slack-driven sag and bows sideways, swings with the bell while hanging, and its tail lags his hands. |
| Glass pane through his body | The pane was square to the line between his hands. | He carries it upright about 0.24 m in front of him, hands on its side edges. At each frame he sets it into the wing's east wall, and that bay glazes as he places it. |
| Sowing in the road | The sow spot was 0.8 m from the field path's centre. | He now kneels at a tilled bed of furrows 3 m off the path, where no crop grows. |
| Barrow | It snapped into his hands and then dropped. He walked through it on the way to the bed. | He lifts it over half a second and sets it down on its legs. The handles match his grip. It is parked on the path, and he steps back off the handles and walks around it. |
| East doors | His hands went through the glass before the doors opened. | His palms meet the glass at the door line and the leaves go out as he pushes. |
| Cameras through glass | Some shot blends flew the camera through a wall or door. | Those cuts no longer blend. The track-side camera stays outside the gable. The west door closes off screen. |

Validator: `window.CLIP3()` checks every limb point (22 bones plus the midpoints of the limbs) and the camera, sample to sample, against every visible solid, and checks feet against the surface under them. Over the whole song at 12 samples a second, it is down from 557 events to about 60. Nearly all that remain are toe-brushes on stair nosings and the hands' grip contact on the barrow handles; the rest are single-sample touches.
