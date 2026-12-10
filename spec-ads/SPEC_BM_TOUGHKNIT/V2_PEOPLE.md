# Buck Mason Toughknit Tubular: v2, people-led ("Mohnton to Mulholland")

Status: rendered 2026-12-05 (BuckMason_Toughknit_spec_v2_PEOPLE.mp4). Passenger re-cast (Latino, beard, longer hair) so the two friends read as different people. Clip 1 used from 2.0 s (face drift at 1.5-1.8 s), clip 2 from 2.05 s (door pass). ~248 credits total.

Built with the hub's tools:
- cinematic-director: commercial playbook (claim + one visible proof), motion budget (one subject action + one camera move + one environmental motion per clip), face clips 3-5 s with no hand action, trim before any melt (failure codes F10 hands, F3 melt).
- CAMERA.md: one move per beat from the grammar table (hook = push-in, pivot = truck past foreground, resolution = crane up and pull back).
- TRANSITIONS.md: each cut carried by motion (whip on the head turn, match on the road).
- HyperFrames: captions, stitch-line graphic, stamp end card, beat-cut to the Suno bed already chosen.

## The idea

Buck Mason's own line for this tee is "From Mohnton to Mulholland." So the ad is a road trip on Mulholland with two friends in an old pickup at golden hour. The passenger asks the hook question as on-screen text, the driver answers with the story, and the cut-aways to the field and the knitting machine are the answer.

Caption track (upper third, same style as v1):
1. "WHERE'D YOU GET THAT TEE?"
2. "GROWN HERE." (cotton field, existing clip)
3. "KNIT IN ONE PIECE. PENNSYLVANIA." (knitting machine, existing clip)
4. "NO SIDE SEAMS."
5. "SEWN IN LOS ANGELES."
End card: TOUGHKNIT TUBULAR TEE / GROWN & SEWN IN THE USA (stamp) / Buck Mason / Shop at buckmason.com

All facts checked on buckmason.com (Toughknit Tubular 2-Pack page: American-grown cotton, knit tubular with no side seams at BM Knitting Mills in Mohnton, PA, sewn in Los Angeles).

## Shots (9:16, 17.5 s, on the existing 83 BPM bed)

| # | Time | Shot | Source | Camera (CAMERA.md) | Hands |
|---|---|---|---|---|---|
| 1 | 0.0-3.0 | Driver, chest-up through the passenger side, laughing, wind in hair, white tee | NEW | Hook: slow push-in, moving on frame one | Out of frame (wheel below the frame line) |
| 2 | 3.0-5.9 | Cotton field, golden hour | existing clip01 | existing | none |
| 3 | 5.9-8.8 | Knitting machine, tube of jersey | existing clip02 | existing | none |
| 4 | 8.8-11.7 | Passenger, profile, looking out the open window, sleeve rippling in the wind | NEW | Pivot: camera trucks past the door pillar in the foreground | Out of frame (arm rests below the window line) |
| 5 | 11.7-13.8 | Wide from behind and above: pickup on a winding ridge road over the city at sunset | NEW | Resolution: crane up and pull back | too small to see |
| 6 | 13.8-17.5 | End card (HyperFrames, stamp) | existing | - | - |

Cost: 3 stills (gen4_image, 8 credits each = 24) + 3 clips (gen4.5 i2v, 5 s, about 64 each = 192). About 216 of the 404 credits left. Cotton field and knitting clips are reused.

## Still prompts (gen4_image, 1080:1920, 1 variant each, reference: white tee)

**S1 driver**
Vertical 9:16 cinematic film still, golden hour: a brown-skinned man in his early thirties driving a vintage 1970s pickup truck, framed chest-up from the passenger seat, mid-laugh, looking ahead through the windshield, wind lifting his hair, wearing a plain white heavyweight crewneck t-shirt with a clean tubular body, warm low sun flaring through the driver window, dusty dashboard edge at the bottom of the frame, hands and steering wheel below the frame line, shallow depth of field, Kodak 35mm film grain, warm Americana palette. No text, no logos, no labels.

**S2 passenger**
Vertical 9:16 cinematic film still, golden hour: a racially ambiguous man in his early thirties in the passenger seat of a vintage pickup, side profile, looking out the open window at hills rolling past, the short sleeve and side of his plain white heavyweight t-shirt rippling in the wind, the window frame and door pillar in soft focus in the foreground, low sun rim-lighting his face, arm resting below the window line out of frame, shallow depth of field, Kodak 35mm film grain. No text, no logos, no labels.

**S3 the road**
Vertical 9:16 cinematic film still, sunset: high wide angle from behind and above a vintage two-tone pickup truck driving a winding ridge road along the top of the hills above Los Angeles, the city haze and gold light in the distance, dry grass and chaparral on the slopes, long shadows, warm Americana palette, Kodak 35mm film grain. No text, no logos, no license plates.

## Motion prompts (gen4.5 image-to-video, 5 s; cinematic-director S1 order: action, camera, environment, end state, constraints)

**M1 (from S1)**
He laughs and glances once toward the passenger seat, then back to the road. Slow dolly push-in toward his face, already moving on the first frame. Wind moves his hair and the sun flickers through the window as the truck drives. Ends on him smiling at the road. Hands stay below the frame. No new people, no text.

**M2 (from S2)**
He keeps looking out the window as the hills pass. The camera trucks slowly right past the door pillar in the foreground. Wind ripples the sleeve and side of his t-shirt; sunlight strobes softly through passing trees. Ends on his calm profile. Arm stays below the window line. No new people, no text.

**M3 (from S3)**
The pickup drives steadily away along the ridge road. Slow crane up and pull back, revealing more of the hills and the city haze. Dust trails lightly behind the truck; the low sun stays steady. Ends wide with the truck small on the road. No other vehicles appear, no text.

## Edit notes

- Use only the first 3 s of each new clip (face clips stay short; trim before any drift).
- Transitions: 1 to 2 a whip pan on his glance toward the passenger; 3 to 4 a match on the tube spinning to the sleeve rippling; 4 to 5 a cut on the beat; 5 to end card the stamp thud.
- Keep the stitch-line unravel under "NO SIDE SEAMS." over shot 4.
- QC: no extra fingers or hands in frame, no text or plates, same tee in both people, -14 LUFS, true peak -1 dBTP.

## v2.5 joins (TRANSITIONS.md)
| Join | Strategy | Detail |
|---|---|---|
| Driver -> cotton (2.62) | Light match | His window flare dissolves into the sun over the field, 0.5 s |
| Cotton -> thread (5.60) | Push-dissolve | Push into the sun (origin 48% 23%) as the thread's first ring starts there |
| Thread -> passenger (7.95) | Shape match | Tube slides onto his tee (x+110, y+650), fades as he fades in |
| Passenger -> road (10.55) | Slide up (crane rise) | Cab drops away, aerial road comes down; ends before his face drifts (~11.2 s) |
| Road -> title (13.25) | Flare through | Sun blooms warm, title settles in its glow |
Passenger clip trimmed: identity drift from 11.2 s (turns to camera, beard changes).
