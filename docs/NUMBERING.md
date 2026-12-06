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
| 040 | 034 | ANECHOIC (draft) |
| 041 | 035 | BACKWASH (draft) |
| 042 | 036 | SOUNDING (draft) |
| 043 | **037** | the next reel |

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
