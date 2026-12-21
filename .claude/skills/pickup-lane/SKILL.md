---
name: pickup-lane
description: >-
  Fix one broken beat in a finished NDCH cut without regenerating the reel: pull the cut's own frames on either side of the beat, make a short pickup from them by the cheapest route (code re-render, free lane, then Runway with the owner's yes), splice it in with the cut's audio untouched, and check length, audio and both joins. Use when a reveal lands early or late, a hand, face or prop glitches, a figure pops, or a 1 to 6 s stretch stalls or reads soft in a reel, Short, MOTICLIPS, THE RECALL, FREQ or REALMS cut; when a Gemini review or release-gate finding points at one stretch; and before proposing to regenerate a whole clip.
---

# Pickup lane

DIRECTION.md rule 41. Full method: `docs/PICKUP_LANE.md` (read "For agents"). Code: `lib/pickup.ts`, `scripts/pickup.ts`.

**You run this, not the owner.** When a finding points at one stretch of 6 s or less, do every step below yourself on the free routes, without asking first. Ask only before a paid route. Report after, in one line: posted number, window, route, cost, join scores, and the re-run gate and Gemini verdicts.

1. Get the window from the finding (Gemini timestamps, the cinetic rhythm map, the owner's note).
2. `npm run pickup -- plan <cut.mp4> --in <s> --out <s> --id <name>`. Spends nothing.
3. Write the prompt for the stretch only, in the cut's look (rule 4). Show it to the owner before any paid route.
4. Make the pickup: code re-render first, then the free lane (`video-wan` from `first.png`), then Runway with the owner's yes.
5. `npm run pickup -- splice <cut.mp4> <pickup.mp4> --plan renders/pickups/<name>/plan.json`. It must PASS.
6. Watch the joins, then rerun the release gate and `gemini-review` on the whole file. Log the use in the trial log in `docs/PICKUP_LANE.md`.

Never stretch a pickup outside 0.8 to 1.25 speed, never re-encode or remix the cut's audio for a pickup, and never use it for a stretch over 6 s (that's a new shot).
