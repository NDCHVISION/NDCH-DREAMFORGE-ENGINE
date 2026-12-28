# Out of credits: the free routes

Owner rule (2026-12-06): when Runway credits run out, the options are written here, not
worked out again each time. Every Runway preflight failure (stills, reels, REALMS clips)
prints a short version of this page (`lib/credit-fallback.ts`).

Production rule 1 still holds: a paid run that can't be finished stops before spending.
This page is what to do next.

## Stills (first frames)

| Route | Cost | Quality and limits | How |
|---|---|---|---|
| Runway `gen4_image` | 8 credits a 1080p image | Best continuity: takes the master and face as references | `reels/express/stills-request.txt` |
| **ChatGPT, project NDCH_IMAGE_AESTHETIC** | Free on the owner's plan | Best free quality (033 HEARTWOOD clips 3-5 rated 9.38-9.4). Upload the master and face stills so the room and the man carry through. Manual: the owner or Claude in Chrome runs it | Same prompt as the stills plan; save the pick to `reels/express/stills/approved/` |
| **FLUX.1-schnell, free lane** | Free (Hugging Face PRO: about 40 min of ZeroGPU a day; after that it falls back to the account's monthly inference credits) | Automated and fast, text only: no references, so continuity rests on the words. Good for concept tests and wide shots without a face; weaker on a recurring face | `npx tsx scripts/stills-to-free-gen.ts reels/express/stills/<ID>.json [clips]`, then push the printed `free-gen/<id>` branch |

A stills plan can carry `free_context` (one sentence describing the room, added to every
converted prompt that referenced the master) and, per still, `free_prompt` (its own wording
for FLUX). The converter refuses a prompt that shows a person but lost its casting words.

## Video (image-to-video)

| Route | Cost | Quality and limits |
|---|---|---|
| Runway `gen4.5` | 12 credits a second | The house standard: 1080p, 10 s clips |
| **Wan 2.2 I2V, free lane** (`video-wan`) | Free (same ZeroGPU quota) | 5 s, up to 832 px, 16 fps. Upscale to 1080x1920 and interpolate to 30 fps before the build. Used for THE ASCENT figure moves. Best on slow, simple motion; a 10 s slot needs two 5 s takes joined by a transition |
| Wan 2.1 I2V, free lane (`video-wan21`) | Free (same ZeroGPU quota) | Automatic fallback when `video-wan`'s Space errors. 480p, Apache-2.0 |
| LTX-Video distilled, free lane (`video-ltx`) | Free (same ZeroGPU quota) | Second fallback. Up to 8 s, fast; LTXV open-weights license, free for companies under $10M a year in revenue |
| Veo in the Gemini app (Pro plan) | Included in the Pro plan's allowance | Strong character motion. Turn off the visible mark in Gemini: Settings, Media Watermark, Off (applies to new videos; SynthID and C2PA stay embedded). Not automated: done in the browser, prompt shown to the owner first |
| Pika Basic (free plan) | Free, 80 credits a month | Pika's pricing page lists watermark-free downloads and commercial use on the free plan, 480p. Browser route; check the page before relying on it |
| Blender shots (`art/recall-reel-v3/blender_shot.py`) | Free (owner's PC) | Real 3D camera, particles and volume light on the approved stills; not character motion. Render with `--gpu-backend opengl` |
| No generation | Free | Camera moves over the approved stills (Remotion, `remotion/`); last resort for a clip, never for a whole reel |

**The ZeroGPU quota is per Hugging Face account, across every Space.** The free-lane fallbacks protect against a broken Space, not a spent quota (40 Wan takes in one request ran it out after 26 on Dec 23, 2026). Split big batches over days, or switch to a route outside Hugging Face (Veo, Pika). Free tiers of Kling, Luma and Hailuo are watermarked or non-commercial: not for NDCH posts.

**One beat wrong, the rest right?** Don't regenerate the clip: make a pickup for just that stretch
(`docs/PICKUP_LANE.md`, DIRECTION.md rule 41). It costs a few seconds of generation, often none.

**Clips made, no edit yet?** The free edit lane cuts them to the voice or song, captions and masters them
(`docs/FREE_EDIT.md`).

## Music

| Route | Cost | Notes |
|---|---|---|
| Suno | Premier plan, already paid | The main source: 6 takes a reel from the seed's `suno_prompt` |
| ACE-Step, free lane (`music-ace`) | Free | Instrumental beds; check -14 LUFS and true peak like any track |
| Shared music library | Free | `music auto` in the render request falls back to it |

## Rule of thumb

Keep paid credits for what only Runway does well: a recurring face in motion and 10 s
continuous camera moves. Prove risky looks (a new effect, a psychedelic layer) on FLUX or in
ChatGPT first, then spend Runway credits on the version that works. Free output passes the
same checks as paid output before it ships.
