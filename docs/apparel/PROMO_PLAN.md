# SONNARA '91 TikTok Shop promo videos: plan (Dec 16, 2026)

Status (Dec 16, 2026): all four rendered and checked, waiting for owner approval to post. Code: `remotion/src/sonnara/` (compositions SonnaraLeavingA/B, SonnaraMemoriesA/B); audio synth: `remotion/scripts/sonnara-audio.py`.

Production lane: free and coded. The print files are already vectors (`docs/apparel/print/*_print.svg`),
so the artwork itself can be animated in Remotion (`remotion/`) with no paid clip credits:
the exit route draws itself across the floor plan; the film strip frames slide and develop.
Product shots come from the Printful mockups (flat + on-model). 9:16, 1080x1920, 8 to 15 s,
H.264 10 Mbps+, -14 LUFS, line on screen from frame one, last frame loops into the first.
Every video gets the TikTok Shop product tag for its shirt.

Each video passes the hook-lab 8 checks before render and again on the file.

## The Art of Leaving Early

### V1 Lived moment (pick)
- 0.0s Floor plan fills the frame, a rust dot already moving off the couch
- 0.5s Line: "You at every party after 10:30."
- 1.5s Route snakes past the table, door swings open, dot is out
- 3.0s Cut to the shirt on a model, then flat front with product tag
- Checks: 1-8 pass. Wins on 7 (viewer's own moment)

### V2 Contrarian (Trial B)
- 0.0s Dot sprinting the route, mid-move
- 0.5s Line: "Leaving early is a skill. Most people never learn it."
- 1.5s Each turn of the route gets a label: "goodbyes skipped", "coat already on", "Irish exit complete"
- 3.0s Shirt reveal
- Wins on 4 (labels pop as events)

### V3 Result first
- 0.0s Dot already at the door, door swinging
- 0.5s Line: "Home by 11. Undefeated."
- 1.5s Rewind: the route plays backwards to show how
- 3.0s Shirt on model

## Memories Never Uploaded

### V1 Lived moment (pick)
- 0.0s Film strip already sliding across the frame, first frame (bikes) centred
- 0.5s Line: "Nobody filmed the best summer of your life."
- 1.5s Frames develop from blank to colour one by one
- 3.0s Shirt on model, then flat front with product tag
- Wins on 7

### V2 Contrarian (Trial B)
- 0.0s A phone storage bar at 100%, cracking
- 0.5s Line: "Your camera roll has 40,000 photos. None of these."
- 1.5s Storage bar breaks into the film strip
- 3.0s Shirt reveal
- Wins on 4 (something breaks). "40,000" is phrased as a typical figure, not a stat about the viewer; swap if it reads as a claim

### V3 Plain claim
- 0.0s Close on frame two, the windshield road, moving
- 0.5s Line: "Some days only exist in your head."
- 1.5s Pull back to all three frames
- 3.0s Shirt on model

## Captions (TikTok, one line + hashtags, no em dashes)
- Leaving Early: "Out the side door before the second goodbye. #introvert #irishexit #graphictee #comfortcolors #tiktokshop #sonnara91"
- Memories: "No cloud. No backup. Just you and whoever was there. #90snostalgia #90skid #graphictee #comfortcolors #tiktokshop #sonnara91"

## Steps
- [x] Shirts live on TikTok Shop (Dec 16)
- [x] Openings: V1 (A) + V2 (Trial B) for each shirt
- [x] Built in Remotion (vector art animated, match cut onto the real product photo, push back into the print for a seamless loop). Hook-lab: all 8 checks pass, 0.5s vs 3s SSIM 0.54-0.64 (moving), first/last frame diff 1-2 (clean loop). -14 LUFS, peak <= -1.2 dBFS, H.264 1080x1920 CRF 16. gemini-review not run (no Gemini key in this session)
- [ ] Owner approves renders, then post on TikTok with the product tag (A and B of each as a Trial pair, same caption, same time)
