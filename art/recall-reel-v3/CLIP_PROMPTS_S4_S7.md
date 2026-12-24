# THE RECALL S4 to S7: motion clips (free lane, Wan 2.2 image-to-video)

Owner asked (Dec 23, 2026) for the stories to move like S3, not camera moves on stills. Five beats per season, one per action line, each from its approved textless master (cropped 9:16), 5 s at 16 fps, 2 takes. Only each take's clean span is used, slowed with optical-flow in-betweens and laid over the master with its detail put back where nothing moves (as S3). Shown to the owner before any generation (standing rule). Every spider keeps eight legs and eight eyes; every prompt locks the camera so the reel's own camera does the moving.

| Season | Slide | Prompt |
|---|---|---|
| S4 | 01 THE ROAD | Static locked camera. The great dark-shelled tortoise walks slowly along the dusty savanna road toward the horizon, one heavy deliberate step after another, dust lifting softly at each foot. Grass sways in a light wind. No camera movement. |
| S4 | 04 THE RIVER | Static locked camera. The tortoise dips both front feet into the dark river and scrubs them clean, ripples spreading out in rings of reflected gold light. Slow and patient. No camera movement. |
| S4 | 05 THE DUST | Static locked camera. The tortoise's clean wet foot presses down into the dry dust and the dust bursts up around it in a slow golden cloud, grains drifting in the light. No camera movement. |
| S4 | 08 THE STONES | Static locked camera. Underwater: the gold spider in his heavy stone-filled cloak sinks slowly down through the dark water, legs spread, small bubbles rising past him toward the light above. Keep eight legs and eight eyes. No camera movement. |
| S4 | 10 THE SURFACE | Static locked camera. Underwater: the gold spider shoots upward toward the bright surface, a trail of bubbles streaming behind him, light rays shifting; the tortoise below keeps eating calmly. Keep eight legs. No camera movement. |
| S5 | 03 THE BET | Static locked camera. The great python stretches its full length slowly along the palm branch, muscles rippling down its body, while the gold spider watches from the end of the branch. Keep eight legs. No camera movement. |
| S5 | 05 THE PIT | Static locked camera. The leopard steps forward onto the hidden pit and drops into it, leaves and earth falling in after him; the gold spider watches from the edge above. Keep eight legs. No camera movement. |
| S5 | 07 THE RAIN | Static locked camera. Water pours from the spider's gourd over the hornets' nest and the hornets swarm out and stream down into the open calabash below. Keep eight legs. No camera movement. |
| S5 | 08 THE DOLL | Static locked camera. The fairy reaches for the bowl of yams held by the gum-covered wooden doll, then slaps the doll and her hand sticks fast to it; the spider watches from the branch above. Keep eight legs. No camera movement. |
| S5 | 10 THE STORIES | Static locked camera. The Sky God's great hand lifts the lid of the golden box and streams of gold light pour out across the land, forming small glowing figures and trees as they fly; the spider stands in the light. Keep eight legs. No camera movement. |
| S6 | 01 THE SMOKE | Static locked camera. Cooking smoke rises slowly from two distant villages on either side, fires flickering, while the small gold spider walks forward on the dark ridge between them. Keep eight legs. No camera movement. |
| S6 | 05 THE EAST | Static locked camera. Beside the cooking pot and fire, the gold son spider grips the rope and hauls it back hard with all his legs, the rope snapping taut. Keep eight legs. No camera movement. |
| S6 | 06 THE WEST | Static locked camera. On the other side, the second son spider braces and pulls the rope back hard toward the fire and drums, the rope going tight. Keep eight legs. No camera movement. |
| S6 | 07 THE SQUEEZE | Static locked camera. The gold spider stands on the path as the rope around his middle is pulled tight from both sides at once; he strains and his legs scrape the ground, light flickering. Keep eight legs and eight eyes. No camera movement. |
| S6 | 09 THE EMPTY POTS | Static locked camera. The two ropes go slack and fall to the ground between the two sons, the village fires far behind dying down to embers. Keep eight legs each. No camera movement. |
| S7 | 01 THE FAMINE | Static locked camera. Crows circle slowly over the lone fig tree standing in the wide river, the water shimmering gold under a dark sky, the cracked earth still in front. No camera movement. |
| S7 | 04 THE DARK | Static locked camera. The crow plucks the last black feather from the gold spider's back and flies away into the dark with the others, the spider left alone on the branch. Keep eight legs. No camera movement. |
| S7 | 05 THE FALL | Static locked camera. The gold spider falls through the dark toward the river, legs spread, and the crocodiles below lift their heads out of the water toward him. Keep eight legs. No camera movement. |
| S7 | 07 THE SOUP | Static locked camera. The crocodile tips the clay pot and mud soup pours out; the spider holds his pot up and the soup drains straight out through the hole in its bottom. Keep eight legs. No camera movement. |
| S7 | 09 THE RIDE | Static locked camera. The crocodile swims steadily across the dark river carrying the gold spider on its back, water folding along its sides, toward the reeds on the far bank. Keep eight legs. No camera movement. |

Done Dec 24, 2026: 26 of 40 takes came back (free quota ran out before S6 IX and all S7); 14 clips used after a frame-by-frame check (picks and spans in `process_clips.py`). S6 IX and S7 keep their Blender shots until the quota resets.

If a take breaks anatomy (legs, eyes) it is dropped, not shown; that slide keeps the code camera and gets a code motion layer (dust, water, smoke, bubbles) instead.
