# QA notes, three stills (Dec 28, 2026)

All three are built and rendered from the Python in this folder. No image generator, photograph, stock or downloaded scene was used. The two people start from the Anny body model (Apache-2.0, MakeHuman CC0 data); clothes, hair and everything else are made here.

Scores out of 10. Blind = a reviewer agent that had not seen the brief (first look / craft). Gemini = Neon, Dec 28, 2026 (overall).

| Still | Blind, round 2 | Gemini, first | Gemini, second | Changed after the last score | Still weak |
| --- | --- | --- | --- | --- | --- |
| THE FITTING | 7 / 9 | 6 | not rerun | nothing | trouser hem folds are stiff; the shears sit in shadow |
| HIGH WATER | 5 / 8 | 5 | 5, then 5.5 after the recompose | nothing | the wave can read as sculpted; the bright doorway sits right behind the glass |
| THE NIGHT PRESS | 7 / 8 | 7 | 6 | nothing | the roofs are plain; the printer is small, so his face does not read on a phone |

- HIGH WATER was slimmed at the hand (5), then recomposed (5.5). THE NIGHT PRESS got a printer who leans back into the pull; its score went from 7 to 6.
- Masters: 4000 x 5000, RGB, sRGB profile embedded. Feed 1080 x 1350, story 1080 x 1920 (composed separately, not cropped).
- Rebuild from an empty folder was proven at one tenth size with `art/rebuild2027.sh`. The full-size masters were rendered in strips and, for THE FITTING and THE NIGHT PRESS, patched (`patch.py`), so a full-size rebuild will match in content but not bit for bit.
- Owner approval: **pending**.
