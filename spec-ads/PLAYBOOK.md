# Spec ad playbook

How an NDCH spec ad gets made, learned on Beardbrand Temple Smoke and Buck Mason Toughknit (Dec 2026).
Read this before starting a new brand. The outreach rules are in `PITCH_LOG.md`.

## 1. Research before any prompt
- Pick a DTC brand that runs many Meta ads (facebook.com/ads/library), mostly static or headline, so a cinematic video is a different look.
- Read the product page and the brand's own story page. Quote them in the spec README.
- **Every on-screen claim and every narration line is checked against the brand's own site.** Buck Mason v2.4 said "Sewn in L.A."; their Toughknit Tubular page says it is made in Mohnton, PA. A false claim sinks the pitch.
- **Never invent their facilities, machines, staff or process as if it were theirs.** Show the idea instead (Buck Mason: a code-drawn thread spiralling into a seamless tube, not a made-up knitting machine labelled "Pennsylvania").

## 2. Story and people
- People sell the ad; product-only reads flat. Keep people and design around AI weak spots: chest-up or head-up, hands out of frame or gloved, one action + one camera move + one environmental motion per clip (`.claude/skills/cinematic-director`).
- Casting is diverse (NDCH casting rule, 2026-12-09): any heritage, majority-group people included; name each person's complexion or heritage in the prompt, and when two appear, make them clearly different people.
- One narrator voice (ElevenLabs via `spec-vo.yml`, Eric is the default), not on-screen dialogue: generated mouths don't move.
- **Cut a shot before it goes wrong.** Check every clip frame by frame for face drift (Buck Mason passenger changed face at 11.2 s), backwards motion, melting hands; trim and let the transition carry the move.
- Give the last line its own beat (title card), then the end card. End card holds at least 2 s.

## 3. Look
- Captions: centred, lower third (top ~1330 px on 1080x1920), sentence case, a real serif (Libre Caslon Text/Display, OFL, in `SPEC_BM_TOUGHKNIT/hyperframes/assets`), soft shadow, **no thick outline** (reads copy-pasted), light bottom scrim for legibility. Never over a face.
- Joins follow `TRANSITIONS.md`: name what the two shots share (light, shape, direction) and pick the strategy; 0.5-0.8 s; no 3 identical joins; no flat colour flashes. Buck Mason's five joins are documented in `SPEC_BM_TOUGHKNIT/V2_PEOPLE.md`.
- Code-drawn graphics (SVG/GSAP in HyperFrames) are free, accurate and glitch-proof; use them for the idea shot.

## 4. Sound
- Suno bed, beat-aligned splice into its own ending; synthesized SFX for the visible actions plus a quiet room tone (mill hum, road) so no shot is music-only.
- Narration about 10 dB over a -11 dB music duck. Rebuildable script: `spec-ads/audio/build_mix_bm_v25.py`.

## 5. Free generation lane
- Stills: `free-gen/request.json`. People: `image-flux-dev` (FLUX.1-dev, real skin texture, state casting explicitly); schnell (`image-flux`) reads plastic on faces, fine for objects and places. Motion: `video-ltx` (LTX-Video, max 736x1280). Falls back to HF inference credits when ZeroGPU runs out. A gpt-image-2 engine is ready on the `free-gen/bm-circular` branch once `OPENAI_API_KEY` is set.
- Runway (`spec-ad.yml`): gen4_image stills 8 credits, i2v about 64 per 5 s clip. **Show the exact video prompts to the user before generating any clip.**

## 6. QC before release (all must pass)
1. `npx hyperframes check` passes (no errors).
2. Snapshot every scene and every join; look at them.
3. Luma jump scan: no unintended frame-to-frame brightness jumps (scripted with ffmpeg signalstats); every big jump must be a known event.
4. Loudness -14 ±1 LUFS, true peak <= -1 dBTP. H.264 1080x1920, CRF <= 18.
5. Claims re-read against the brand site one last time.
6. Drive share copy under 7.5 MB (two-pass ~3 Mbps), uploaded to the brand folder; pitch log updated.
