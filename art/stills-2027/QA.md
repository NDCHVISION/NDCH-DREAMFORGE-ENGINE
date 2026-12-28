# QA notes, three stills (Dec 28, 2026)

All three are built and rendered from the Python in this folder. No image generator, photograph, stock or downloaded scene was used. The two people start from the Anny body model (Apache-2.0, MakeHuman CC0 data); clothes, hair and everything else are made here. Blind scores are from a reviewer agent that had not seen the brief (first look / craft, out of 10).

| Still | Blind score, round 2 | Fixed after that round | Still weak |
| --- | --- | --- | --- |
| THE FITTING | 7 / 9 | loose thread end now meets the spinneret; needle is plain steel with a clear eye | the trouser hem folds are busy; the shears sit in shadow |
| HIGH WATER | 5 / 8 | hair regrown strand by strand; finer brow; collar closed round the neck | thick fingers; closed-fist grip; a gap between the waterline and the wave; the lower coat is very dark |
| THE NIGHT PRESS | 7 / 8 | torn edge roughened; hair regrown | the printer is small, so his face does not read on a phone |

- No blind round has scored the pictures since those last fixes. They were checked by eye only.
- Masters reopened: 4000 x 5000, RGB, sRGB profile embedded. Feed 1080 x 1350, story 1080 x 1920 (composed separately, not cropped).
- Rebuild from an empty folder was proven at one tenth size with `art/rebuild2027.sh`. The full-size masters were rendered in strips and then patched where noted (`patch.py`), so a single full-size rebuild will match in content but not bit for bit.
- Gemini Neon review: **pending**. Uploading in the Gemini app asks the account owner to accept a rights notice.
- Owner approval: **pending**.
