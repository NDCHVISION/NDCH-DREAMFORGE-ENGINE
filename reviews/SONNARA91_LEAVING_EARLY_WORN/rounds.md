# Gemini review: SONNARA '91 Leaving Early worn tee (Dec 21, 2026)

Run by hand in the Gemini app on Helium (no API key in the hub; rule 36 names Neon). 720p review copies. Status: **not passed, round cap reached**.

| Round | File | Score | Main findings | Triage |
|---|---|---|---|---|
| 1 | v1 | 7.4 | Major: near-static opening; major: glossy trousers in the door shot. Minor: stalled ending, small subtitle, stiff hands, hard loop | All fixed or attempted in v2 |
| 2 | v2 | 6.8 | Trousers and subtitle fixed. Major: opening torso still reads static; major: warped hand at the end of the door shot; major: stalled ending. Minor: AI badge over the plan, audio ends flat | Reordered for v3: door walk opens, party shot dropped, tail cut while the hands move, badge made solid. Audio rejected: the bed is cut on the beat to loop |
| 3 | v3 | none given | Ending fixed. Major: opening hook lacks energy. Minor: floor-plan cut reads flat. Loop still a jump | Open |

Cause of the opening note, found after round 3: `shot()` in `build.py` locks the camera to the print, so the walk is cancelled out and the shirt sits still in frame.
Proposed fix: open wide with the print free to move, no close-up on frame one.
