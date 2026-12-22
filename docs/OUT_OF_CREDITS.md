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
| No generation | Free | Camera moves over the approved stills (Remotion, `remotion/`); last resort for a clip, never for a whole reel |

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
