# Job: MOTICLIPS 004 HUNGER WAITS and 005 NO OTHER SIDE

## Request (Dec 26, 2026, 10:12 PM CT, word for word)
"/persist I believe we finished this one , added a few tools start incorporated blender   see where we are in the overall preocess and finish up the next 2 needed."

Answers (Dec 27): finish line "Yes, start"; scheduling "Yes, schedule after my OK" (YouTube, Instagram, Facebook, X once the owner approves; TikTok when its 10-day window opens).

## Where the process stood
- 002 GOLD IN THE CRACKS: v4, scheduled for Sat Dec 26 (YouTube Sun Dec 27).
- 003 PULLED BACK: v7 (Blender arrow), scheduled for Sat Jan 2 (YouTube Thu Jan 7), kits 016 and 017.
- Next two: 004 HUNGER WAITS (reel Sat Jan 9, carousel Tue Jan 19, should be done by Dec 30) and 005 NO OTHER SIDE (reel Sat Jan 16, carousel Tue Jan 26, should be done by Jan 6).

## Finish line (each reel)
1. [ ] Brief in art/<slug>/BRIEF.md, Gemini concept check, built around its notes
2. [ ] Five textless slides (ChatGPT, NDCH_SYMBOLS_REALITY), anatomy and physics checked, 9.5+ or a stated reason; 4:5 carousel and 9:16 versions with lines
3. [ ] Reel: 1080x1920, 10+ Mbps, -14 ±1 LUFS, true peak -1 dBTP or lower, hook on frame one, loops, physical-error check, release gate; Blender for props that cross shots
4. [ ] Gemini video review and fixes
5. [ ] Cover with the NDCH logo in the fixed MOTICLIPS cover chat
6. [ ] Post kit in posts/artifacts (X, location tag, first comment, hashtags), all in the hub through a PR
7. [ ] Owner approval, then scheduling (YouTube, Instagram, Facebook, X; TikTok when its window opens)

## Status
| Check | 004 HUNGER WAITS | 005 NO OTHER SIDE |
| --- | --- | --- |
| 1 Brief + Gemini concept | done: Gemini 5.5, then 8.5 BUILD IT, its 2 blockers fixed (reviews/MOTICLIPS_004/) | done: Gemini 6.5, 8.0, then 8.5 BUILD IT, no open blocker (reviews/MOTICLIPS_005/) |
| 2 Slides | done Dec 27: five slides locked in ChatGPT NDCH_SYMBOLS_REALITY, chat "Wolf Image Grading" (c/6b31e85a-7e24-83e9-aab7-812b3481f90f), 6.3 Astra grades 01 9.46, 02 9.48, 03 9.62, 04 9.52 (V2), 05 9.61; 4:5 and 9:16 versions still to cut | slide 01 in chat c/6b31f571-e268-83ea-97c8-db2f57a01269: V1 8.34 (arm from trouser leg), V2 8.87, V3 8.92 (legs read as a second person); V4 asked with the camera behind his right shoulder, boot soles to camera (may or may not have sent when the panel dropped) |
| 3 Reel | clips generated Dec 28 (owner said go): release free-hunger-waits-clips; picks burst take2, ear take1, load take1 (frames 0-48; later frames turn the head to camera), return take1; ear take2 and load take2 rejected (snow explosion, head turns). Picture build art/hunger-waits/reel/render.py, first contact sheet OK; VO and music wait on Astra | open |
| 4 Gemini review | open | open |
| 5 Cover | open | open |
| 6 Kit + PR | open | open |
| 7 Approval + schedule | open | open |

## Log
- Dec 27: Blender bridge (art/no-other-side/blender/bridge_blender.py): shots wide5, void1, side2, sway4; BRIDGE_ONLY=1 renders a transparent bridge with haze, 3 s a frame at 360x640.
- Dec 27: music candidates downloaded: 004 mineral-stillness / basalt-tides; 005 concrete-clockwork / drum-tick-crucible (all unused library takes).
- Dec 27: Blender snow layer done (240 frames). Blender snow layer (art/hunger-waits/blender/snow_blender.py, bpy 5.3.1) rendering 240 frames to /home/claude/hw/snow.
- Dec 27: branch claude/moticlips-004-005 from main. Earlier this chat, a PULLED BACK v1 was pushed to branch free-gen/pulled-back-pose (superseded by v7 on main; ignore it).

## Failed / tried
- Gemini image generation failed all afternoon Dec 27 (empty replies, "I encountered an error", hangs over 5 min) on Neon and Auto. Not usable for slides today.
- Free lane stills (Z-Image Turbo, releases free-hunger-waits-slides and -2): generic stock wolves, front-lit, a moon in the sky, poses not followed; Qwen-Image failed. Below the 9.5 bar; only 02 THE MOUND round 2 is usable as a reference.
- Blender full gorge (rocks and volume fog) read blocky and dark; switched to bridge-only mode (BRIDGE_ONLY=1, transparent, distance haze in the materials) to composite over photoreal plates.
- Claude in Chrome side panel stopped answering (owner away). Working in the desktop app's built-in browser: Gemini is signed in (Roman Banks, Pro), ChatGPT is NOT signed in there. So slides are made in Gemini (Images, Neon) instead of ChatGPT; ChatGPT-only steps (MOTICLIPS cover chat, Astra 6.3 wording pass) wait for the owner.
- Background tabs in the built-in browser don't send: front the tab (tabs_select) before clicking Send.
- Gemini round 3 message was lost on a reload; round 2's BUILD IT with both blockers fixed stands (changed_since recorded).

## Next step
- Astra wording check for both reels not yet sent (the second tab failed); send it in the main tab after the 005 slides.
- Video prompts for 004 shown to the owner Dec 27 (art/hunger-waits/ai/clips.json); waiting for "go" before generating.
004 slides in Gemini (tab-1), download each via JS anchor to C:\Users\nkrum\Downloads as hw_0N_*.png, stage, check.
