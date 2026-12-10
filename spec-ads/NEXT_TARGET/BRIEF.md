# Brief: prep the next spec-ad target (for another agent)

Read spec-ads/PITCH_LOG.md (what was pitched, outreach rules) and spec-ads/PLAYBOOK.md (how a spec is made and checked) first.

## Pick the brand
- DTC brand that runs many Meta ads (check facebook.com/ads/library), mostly static or headline ads, so a cinematic product-only video is a different look.
- Product with a human story: people are welcome. Design around AI weak spots (chest-up or head-up framing, hands out of frame or gloved, short 3-4 s face clips, hand inserts as separate shots).
- Shortlist to check first: Fellow (coffee gear), Bellroy (leather), Brightland (olive oil). Pick one, say why, with Ad Library evidence (ad count, formats).

## Deliver (no generation yet)
1. Brand notes: the product, the story the brand tells about it on its own site (quote the page), claims you may put on screen (each verified on the brand's site).
2. Concept: a human moment with a hook (a conversation, a car ride, a reaction), 4-6 shots, 12-18 s, 9:16, captions centred in the lower third (see PLAYBOOK.md), end card (product, one verified line, brand, URL). Use the hub's tools: .claude/skills/cinematic-director (shot list, motion budget, failure modes), CAMERA.md (one move per beat from the grammar table), TRANSITIONS.md, video-shotcraft, HyperFrames.
3. Still prompts for each shot (free FLUX lane first: free-gen/request.json with engine image-flux, 768x1344, HF PRO quota; Runway gen4_image only if FLUX can't do it). Do not run Runway without the user seeing the prompts.
4. A Suno-style music prompt (instrumental, BPM, instruments, arc).
5. Contacts: the growth/digital lead and the creative lead on LinkedIn (names, titles, profile URLs), plus any published marketing email. Do not contact anyone.
6. A 200-character LinkedIn connect note and a 4-sentence follow-up, in the PITCH_LOG pitch style.

Save everything in spec-ads/<SPEC_ID>/README.md on a new spec/<brand> branch and stop for the user's review.
