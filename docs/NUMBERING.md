# Reel numbering

Every NDCH reel has two numbers:

- **Posted number:** the public one, printed on the cover and in the post (`030 RECEPTION`).
  This is the number viewers see, and it never changes once a reel is out.
- **Engine number:** the one in the seed's file name and `reel_id` (`NDCH_036_RECEPTION`).
  The build rules ("from 037 on") are keyed to this one.

From 029 AXIOM on they differ by 6, because six seeds were written and never produced.

| Engine | Posted | Reel |
| --- | --- | --- |
| 022 | 022 | THE STATUE |
| 023 | none | TIDE (never produced) |
| 024 | none | LENS (never produced) |
| 025 | none | DRIP (never produced) |
| 026 | none | STRING (never produced) |
| 027 | none | KEEL (never produced) |
| 028 | none | ECLIPSE (never produced) |
| 029 | 023 | AXIOM |
| 030 | 024 | FRAMES |
| 031 | 025 | PARALLAX |
| 032 | 026 | INVENTORY |
| 033 | 027 | BEARING |
| 034 | 028 | RUN |
| 035 | 029 | PRESENCE |
| 036 | 030 | RECEPTION |
| 037 | 031 | SAME IRON |
| 038 | 032 | FREE FALL |
| 039 | 033 | HEARTWOOD (draft) |
| 040 | 034 | ANECHOIC |
| 041 | 035 | BACKWASH (draft) |
| 042 | 036 | SOUNDING (draft) |
| 043 | 037 | MAYBE (draft) |

So a rule that says "from 037" starts with the next reel, posted **031**. That covers the
production rules and the camera rule (`lib/production-rules.ts`, `CAMERA.md`) and the Suno
prompt rule (`lib/suno.ts`). The older "from 033/035/036" rules in `scripts/express-build.ts`
and `lib/` are engine numbers too: 033 = posted 027, 035 = 029, 036 = 030.

## The rules that keep it straight

- Every seed states `posting_number`. From engine 037 the builder refuses a seed without
  one (`postingNumberProblems` in `lib/production-rules.ts`), and `production-rules.test.ts`
  checks this table against every seed.
- The six unproduced seeds keep their files and carry `"posting_number": null`. A blank
  **Run workflow** (`express-build.ts --next`) skips them, so it never renders an old seed
  by accident.
- Posted numbers are never reused or renumbered. Engine numbers are never reused either; a
  new seed takes the next engine number (037, 038, ...) and the next posted number
  (031, 032, ...).
- To produce one of the six after all, copy it to a new seed with the next engine number
  and give it the next posted number, so the current rules apply to it.

The older full-pipeline folder (`reels/NDCH_0NN_*`, before 022) has its own history,
including two 010s and a 015A. Its numbers weren't audited here; `posts/POST_KIT.md`
starts at 021.

## Reposts carry a Roman numeral (owner, Dec 28, 2026)

When a new cut of a reel goes out on a platform where an earlier cut of it is already live,
mark it so viewers can tell it is an update and not a duplicate.

- **The mark:** a Roman numeral after the posted number, with a space: `032 II`, then
  `032 III`. The posted number itself never changes, and the engine number is untouched.
- **Where it goes:** everywhere that platform shows the posted number. YouTube
  `032 II | FREE FALL 🪂 #philosophy #motivation`, TikTok `032 II| FREE FALL`, LinkedIn
  `032 II | FREE FALL`, Facebook `FREE FALL · NDCH 032 II`, the signature close
  `FREE FALL · 032 II · NDCH Dreamforge`, and the cover's number line (`032 II`).
  Instagram has no title line, so there the cover carries it.
- **Only where the earlier cut is live.** A platform posting the reel for the first time
  uses the plain number, even if it is the newer cut (032 v2 on Facebook and X on Jan 7,
  2027 stays `032`).
- **Covers:** a repost on Instagram, YouTube or TikTok needs a cover with the numeral on the
  number line. Keep the rest of the original cover so the two read as the same reel. The
  NDCH logo rule still applies.
- **The kit:** the repost gets its own entry in the reel's JSON (its own `schedule` dates and
  copy), and its note says which cut it replaces and where the earlier cut is live.
- Posts already scheduled before this rule are left as they are.

## The velvet R (owner, Dec 29, 2026)

Every re-release (a newer cut or edition of a piece that already went out) carries a **crimson velvet R** with a thin gold
edge on its cover, so viewers see at a glance that it is new. It goes on the same cover as the original.

- **Placement (owner, Dec 29, 2026):** small, all the way in the top right corner, on the velvet, off the card. The same
  on every cover. About 120 px tall on 1080x1920. Never over a face, the title, the number line or the NDCH logo.
- **Two files per cover** in `assets/covers/re-release/`: `<cover name>_R` has it in the corner of the full cover (YouTube,
  Facebook); `<cover name>_R_grid` has it lower, for Instagram and TikTok, whose profile grid shows only the middle 3:4
  and would cut the corner off. The letter itself is `velvet_R.png`.
- **Instagram always takes `_R_grid`** (owner, Dec 31, 2026, after seeing the corner R cut off on the profile grid with
  023 AXIOM). Never upload the plain `_R` file there, and hand him only the `_R_grid` file for Instagram.
- **Below the reel icon** (owner, Dec 31, 2026): Instagram lays its white reel icon over the top right of the grid crop, and it
  hid the first `_R_grid` letter on 023 AXIOM. So the `_R_grid` letter sits lower: centre y 500 on 1080x1920, at the right
  edge. If that lands on a title or the logo, go lower still (REALMS 002 II uses 780). Check it with the icon drawn on.
- **New cover:** add a line to `assets/covers/re-release/all.py` (cover, and the grid version's centre x, centre y, height) and run it.
- **Only the new cut gets it.** The original post keeps its original cover.
- It is drawn as an object on the cover, never as an R in a circle (that reads as a trademark sign).
- The numeral rules below and above still hold for titles and number lines.

## Editions

Owner, 2026-12-29: a newer edition of a piece that is already out, or already booked, keeps its number and adds **II**
(then III). The first one keeps the plain number. Put it in the title, the description, the cover and the cuts' titles.

| Piece | First edition | Newer edition |
| --- | --- | --- |
| REALMS 002 SOVEREIGN, "I Am Sovereign" | `REALMS 002`, Dec 30, 2026 | `REALMS 002 II`, the Blender film, from Jan 6, 2027 |

- **II is not B.** `002B` is a different song in the same realm ("I Belong to Myself"). `002 II` is the same song, filmed again.
- A fixed file that replaces an unreleased one is not an edition and gets no II.
