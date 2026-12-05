# Brief: prep the next spec-ad target (for another agent)

Read spec-ads/PITCH_LOG.md first (what was pitched, and the outreach rules learned).

## Pick the brand
- DTC brand that runs many Meta ads (check facebook.com/ads/library), mostly static or headline ads, so a cinematic product-only video is a different look.
- Product photographs beautifully on its own: glass, metal, leather, liquid, ceramics. No product that needs a person wearing or using it.
- Shortlist to check first: Fellow (coffee gear), Bellroy (leather), Brightland (olive oil). Pick one, say why, with Ad Library evidence (ad count, formats).

## Deliver (no generation yet)
1. Brand notes: the product, the story the brand tells about it on its own site (quote the page), claims you may put on screen (each verified on the brand's site).
2. Concept: 4 shots, 12-18 s, 9:16, captions in the upper third, end card (product, one verified line, brand, URL). No people, no hands.
3. Still prompts for each shot (free FLUX lane first: free-gen/request.json with engine image-flux, 1088x1920; Runway gen4_image only if FLUX can't do it). Do not run Runway without the user seeing the prompts.
4. A Suno-style music prompt (instrumental, BPM, instruments, arc).
5. Contacts: the growth/digital lead and the creative lead on LinkedIn (names, titles, profile URLs), plus any published marketing email. Do not contact anyone.
6. A 200-character LinkedIn connect note and a 4-sentence follow-up, in the PITCH_LOG pitch style.

Save everything in spec-ads/<SPEC_ID>/README.md on a new spec/<brand> branch and stop for the user's review.
