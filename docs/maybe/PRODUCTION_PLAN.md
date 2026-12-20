# 037 MAYBE (engine NDCH_043): production plan

Seed: `reels/express/drafts/NDCH_043_MAYBE.json`. It is the first hamlet-shape reel (DIRECTION.md rule 39). The source is Sai Weng's horse from Huainanzi chapter 18, told straight (rule 38). **Status: the script is drafted and builds cleanly. Nothing has been generated.**

## How the script was made

1. Claude drafted it (2026-12-19).
2. The owner ran it through the Perplexity reel maker and Asta 6.3.
3. Claude tightened the result. The changes are listed in the seed's `amea_review.changes_from_the_perplexity_pass`.
4. Shortened the hook's first sentence to 6 words ("A farmer's only horse bolted north."). The build's opening rule allows 8 at most.

## Source check (Huainanzi 18, 人間訓)

An old man living near the frontier loses his horse to the Hu lands. The people console him, and he asks how they know it is not a blessing. Months later the horse returns leading a fine Hu horse. His son, who loves riding, falls and breaks his thigh. A year later the Hu invade and the able-bodied men take up bows. Of the men near the frontier, nine in ten die (死者十九). Because of his lameness the son survives, and father and son are both spared. The script keeps every one of these beats in order.

## Steps

- [x] Script and seed (the beat map reads as hamlet; rotation is open after 036 SOUNDING's man_in_hole)
- [x] Owner approves the script (2026-12-19)
- [x] Research and references (2026-12-19): `docs/maybe/REFERENCE.md`. Hexi Corridor oasis farm, Qilian peaks, a Han beacon tower, Western Han commoner dress, and Mongolian-type horses
- [x] Stills (2026-12-19), made in ChatGPT (NDCH _IMAGE_AESTHETIC, one chat): refs master, farmer, son and horses in `reels/express/stills/refs/NDCH_043_*`; clip stills 1 to 5 in `reels/express/stills/approved/NDCH_043_clip0*.jpg`; the clip 5 frame matches the hook for the loop. Plan for a Runway redo: `reels/express/stills/NDCH_043_MAYBE.json`
- [x] Edit-flow pass (2026-12-19, `.claude/skills/edit-flow`): each join's note names what carries the eye and the ear; clip 2 into 3 is now a hard cut on the guqin pluck (clip 2 has no downward motion for the old slide to follow); four `sound_events` (spanning trot, the scream leading the cut, the marching tramp, the dawn walk in the music's valley); motion prompts 1 to 4 updated; free-lane halves and the clip 4 retime are specified in the i2v file's `flow_pass`
- [ ] Motion prompts (`reels/express/i2v/NDCH_043_MAYBE.json`) approved by the owner
- [ ] Clips: Runway gen4.5 for 1 and 3 (about 180 credits), Wan free lane for 2, 4 and 5
- [ ] Suno takes from `suno_prompt` (guqin and xun, no erhu), then the cinetic take shootout
- [ ] Narration, express build, end card "DON'T NAME IT YET.", gemini-review, `release:gate`
- [ ] Post kit: caption, hashtags, location tag Jiayuguan Pass, first comment
