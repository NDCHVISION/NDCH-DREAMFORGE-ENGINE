# Proper Cloth Custom Fit v5 (people-led)

Why rebuilt: v4 showed a tape measure, a chalked cutting table and "Book a fitting". Proper Cloth's model is online:
answer 10 questions, Smart Sizes adjusts 16 fit points, made to order, delivered in about 2 weeks, first shirt remade free if not perfect.

## Claims (all from propercloth.com, Dec 2026)
- "Off-the-rack shirts fit just a handful of people." (/custom)
- 10 questions; Smart Sizes adjusts 16 independent fit points (/custom, /wtf)
- Made to order (/about); about 2 weeks to the door (/perfect-fit-guarantee, /get-started/big-and-tall)
- "If your first shirt isn't perfect, we'll remake it—free of charge." (/perfect-fit-guarantee); "Perfect Fit Guarantee" is their name for it
- CTA "Create your size" (their button text)

## Shots (18.3 s)
| t | Shot | Source | Join in |
|---|---|---|---|
| 0-3.45 | Rack of identical white shirts | FLUX (PC_rack take 1) | - |
| 2.95-8.1 | Code: baggy outline, 16 fit points light, tailored outline | SVG/GSAP | Push-dissolve: white shirts become the white line drawing |
| 7.6-10.55 | Man walking in SoHo, chest-up, light blue shirt | FLUX (PC_soho_walk take 2) | Shape match: tailored outline settles onto his shirt |
| 10.05-12.6 | Shirt box at a green door | FLUX (PC_box take 1) | Light match on warm morning light |
| 12.0-16.45 | Man on a Manhattan rooftop at dusk, white shirt | FLUX (PC_rooftop take 2) | Crane rise from the doorstep |
| 16.1-18.3 | End card: Proper Cloth / PERFECT FIT GUARANTEE / Create your size / propercloth.com | code | fade |

Narration: Eric (spec-SPEC_PC_PEOPLE-vo). Mix: spec-ads/audio/build_mix_pc_people.py. Cost: $0 (FLUX on HF PRO, ElevenLabs plan).

## v6 (2026-12-06)
- Cold open 0-1.05 s: tailored outline with the 16 fit points snapping on (tick burst), punch-cut into the rack. First frame works as a thumbnail.
- SoHo and rooftop stills animated with LTX-Video (Lightricks/ltx-video-distilled, free on HF PRO via free-gen `video-ltx`): SoHo take 1 (walks toward camera, face stable), rooftop take 2 (turns from skyline toward camera, neutral; take 1 rejected: grin + face shift). Wan 2.1 Space errors (RuntimeError) as of this date.
- Motion prompts approved by the user before generation.
