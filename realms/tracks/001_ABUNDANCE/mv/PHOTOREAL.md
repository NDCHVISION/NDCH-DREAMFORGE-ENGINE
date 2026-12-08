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
