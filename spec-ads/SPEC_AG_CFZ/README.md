# American Giant, Classic Full Zip: "Worn in, not out." (v1, 2026-12-06)

17.9 s 9:16. Cost $0 (FLUX + LTX-Video on HF PRO, ACE-Step bed, ElevenLabs plan narration).
Why American Giant: research in spec-ads/NEXT_TARGET/RESEARCH_2026-12-06.md. Meta Ad Library (page 273117119409641, US, 2026-12-06): ~10 active ads, all static, 0 video.

## Claims and sources
- Classic Full Zip launched Feb 2012 (press; year counter 2012-2026)
- "get better with every wash" (American Giant launch release, GlobeNewswire 2012)
- Carolina-grown cotton (american-giant.com/pages/10-year-cfz); "grown, sewn & shipped entirely in the U.S.A." (their own Meta ad, active 2026-11)
- "made to be worn in, not out" (american-giant.com product copy)
- "The Greatest Hoodie Ever Made" (Slate, 2012; American Giant uses it on product pages); credited "— Slate" on screen

## Shots
| t | Shot | Source | Join in |
|---|---|---|---|
| 0-4.15 | Navy fleece + zipper macro, code year counter 2012-2026 | FLUX AG_fleece_macro take 1 | - |
| 3.6-7.45 | Carolina cotton field at sunrise | FLUX AG_cotton_field take 2 | Texture match dissolve |
| 6.9-10.6 | Man on a job site, hood up, hands in pouch, turns his head | LTX take 1, first 2.8 s slowed 1.3x (later he turns away) | Light match on sunrise |
| 10.25-14.2 | Father and son laughing on porch steps | LTX take 1 (take 2 rejected: grin too wide) | Slide following his look |
| 13.85-15.9 | Title: The Greatest Hoodie Ever Made. — Slate | code | Warm dip |
| 15.8-17.9 | End card: AMERICAN GIANT / MADE IN THE USA / The Classic Full Zip / american-giant.com | code | fade |
Faces are never carried across shots (FLUX cannot keep identity), so each shot stands on its own.

## Contacts (not yet contacted)
Lauren Milroy Young (VP Marketing), Darcy Pollock (Sr Director Customer Acquisition & Retention), Daniel Replogle (Art Director); Press@american-giant.com (their published press address).

## v2 (2026-12-06): 9.5 pass, all free
- Cold open 0-0.62 s: flash of the porch laugh (a face on frame one), punch cut into the fleece on a synthesized metal-zipper sound.
- LTX re-rolled at 736x1280 (Space max height 1280), 3 takes each; job site take 2 (faces camera, slow push-in, stable face), porch take 3 (the men turn to each other and laugh).
- One grade across all shots in the post pass: colorbalance (navy shadows, warm highlights), contrast 1.04, saturation 0.94, then vignette + grain.
- Porch ambience (birds), zipper hook; year ticks moved to 0.62 s; Eric line 1 at 0.75 s.
- Music still the free ACE-Step bed: swap in a Suno Americana instrumental when the user drops one in (re-splice on the beat).

## v3 (2026-12-06): real skin
- Plastic skin came from FLUX.1-schnell. New free engine `image-flux-dev` (FLUX.1-dev on HF PRO, 28 steps, guidance 3) with a realism suffix (pores, fine lines, no retouching, 35mm Portra 400, film grain).
- First dev round drifted to white casting; re-rolled with explicit casting (Latino man on the job site; Black father and son on the porch). Picks: jobsite take 2, porch take 1 -> LTX 736x1280: jobsite take 1, porch take 2.
- Suno instrumental "SPEC AG Classic Full Zip" (Americana, 3:10 version) generated and downloaded as WAV to the user's Downloads (Premier, 3 downloads this cycle); swap in when uploaded.
- PLAYBOOK lesson: use FLUX.1-dev for people (schnell reads plastic); always state ethnicity explicitly in people prompts.

## v4 (FINAL candidate), 2026-12-06
- Music bed swapped to the user's Suno track "SPEC AG Classic Full Zip" (`spec-ads/audio/AG_suno_ClassicFullZip.mp3`), splice 6.548 → 176.657 s on the beat, so the spot ends on the song's real outro.
- Picture, captions, narration and SFX are the same as v3. Grade + vignette + grain post pass.
- QC: 17.90 s, −14.0 LUFS, −1.5 dBFS peak, clean fade to silence at the end.

## v5 FINAL, 2026-12-06
- Porch flash cold open removed (read as confusing); opens on the zipper macro with the zip sound, year counter from 0.30 s.
- Suno bed now starts on its first full-strength beat (offset 1.416 s, splice 9.311 -> 177.842 s), so the music hits on frame one.
- Porch LTX clip has a doubled drawstring tip; user chose to leave it.
- Drive (link-only): folder 1dJlcsxkN_88gOBmxtKu5I01MxSv8N2XS.
