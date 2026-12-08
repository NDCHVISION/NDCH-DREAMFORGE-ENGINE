# Lessons: 035 BACKWASH (December 2026)

What made BACKWASH better, and what to do from the start next time.

## Production: free lane first, Runway only for faces
- Stills: FLUX (free) drew better scenes than Runway gen4_image for wide and no-person shots.
  Runway keeps the recurring face (it takes the face reference).
- Video: Wan 2.2 (free) for wide and no-person clips, slowed 0.5x with motion interpolation
  and upscaled to 720x1280 (it suits water and crowds), Runway gen4.5 only for face clips.
  BACKWASH cost 180 Runway credits instead of about 580.
- Prove a hard shot with 3-4 framings x 3 takes on FLUX before any spend. The collision came
  from one framing ("side view, two waves from left and right meet in the centre") while three
  other framings drew generic crashes.
- Words that break prompts: "crimson core" turns spray into fire; "vertical wall" draws a cliff;
  "No people" and "face" (even a sea wall's face) trip the stills plan check.
- Image and video models will not draw a stylised effect like multiple exposure: build it in the
  engine (clip_grade echo), where it is free and controllable.

## Finishing
- Mixed sources only read as one film with one grade: clip_grade look "ndch_gold" on every clip,
  grain, vignette, sharpen on upscaled clips (CAMERA.md, Finishing look).
- Confine effects so the hero stays solid (echo_top): the idea of the reel in one image.
- A shifted echo on a still horizon stacks a second horizon and reads as an AI defect. On wide sea or sky shots use echo_mode "radial" with echo_center measured on the real horizon: the sky bursts into rays and the horizon stays single (owner picked it over a swirl, 2026-12-08).
- A reel without its own music fails the loop seam (the fallback bed fades out). Give every reel
  candidates in reels/express/music/<ID>/candidates (free ACE-Step works) before the first render.
- Keep the Runway clips: a failed release check is re-rendered with the same cache_bust and
  voice_only=1, at 0 credits.

## Story and pacing (see DIRECTION.md rule 35)
- The strongest image (the collision) belonged in the first two seconds.
- Plan peaks and valleys before prompting, not after.
