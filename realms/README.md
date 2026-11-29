# REALMS

A 13-song affirmation series. Each track is one "realm" (a life area), sung in first person.

## Pipeline

1. **Brief.** ChatGPT, in the project "NDCH UNIVERSAL PROMPT ARCHITECT", writes the realm brief.
2. **Package.** The Perplexity space "NDCH REALMS ADVANCED" turns it into the Suno package:
   - Title
   - Style (at most 950 characters)
   - Lyrics (at most 4,800 characters)
   - Exclude
   - Settings
   - Review
3. **Generate.** Suno, Advanced mode, v6, Max Mode on, Variety set to Normal.
   - Make 3 Creates, which gives 6 takes. Two Creates use the vocal sex the package suggests; one uses the other.
   - Title every take `PERP ADV <REALM> REALM`.
   - Weirdness and Style Influence are set per realm; see the table below.
4. **Score.** Every take is downloaded as MP3 and scored by `score_takes.py`, kept outside the repo. It measures:
   - how many of the sheet's words a speech model hears
   - whether the hook line lands
   - loudness and dynamic range
   - internal dropouts
   - length
   - whether the song ends softly or is cut off
   - **flavor**: how much the timbre changes from one 8-second section to the next, so an arrangement that moves wins a close call
5. **Pick.** The best take per realm, or the owner's pick when he has one.
6. **Hand off.** Each pick gets a folder under `tracks/` holding the song, `lyrics.txt`, `style.txt` and `SONG.md`.

## Picks (2026-11-28)

| # | Realm | Take | Length | Score | Lyrics heard | Flavor | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 001 | Abundance | — | | | | | waiting for the owner's favorites |
| 002 | Sovereign | — | | | | | waiting for the owner's favorites |
| 003 | Infinite Mind | — | | | | | not generated yet |
| 004 | Genesis | `5ddb2136` | 3:27 | 87.9 | 89% | 0.42 | **first handoff**; binaural DreamForge; see `tracks/004_GENESIS` |
| 005 | Mastery | — | | | | | waiting for the owner's favorites |
| 006 | Sanctuary | — | | | | | waiting for the owner's favorites |
| 007 | Magnetism | `3a94d9c9` | 3:07 | 85.0 | 99% | 0.36 | hard stop at the end, needs a short fade |
| 008 | Momentum | `56c82030` | 3:00 | 90.9 | 91% | 0.34 | 3 of 6 takes scored |
| 009 | Foresight | `e15d0ca1` | 3:17 | 87.9 | 100% | 0.39 | |
| 010 | Flourishing | `29202578` | 2:58 | 83.0 | 89% | 0.34 | flattest realm; clean fade |
| 011 | Legacy | `f5cf6e48` | 3:18 | 92.2 | 99% | 0.39 | owner's pick; widest dynamics in the set |
| 012 | Freedom | `634c17ad` | 4:10 | 89.4 | 97% | 0.36 | over 3:00, so it needs a short cut for Reels |
| 13 | Bonus | `36b47108` | 2:58 | 92.0 | 97% | 0.29 | Genesis with the wrong style; owner likes it |

Alternates worth a listen:

- **Legacy:** `f5488d70` (93.2, flavor 0.44) and `013d2add` (flavor 0.46, the highest in the set)
- **Freedom:** `fb6b540a` (4:35, more dynamics)
- **Genesis:** `ef9c2eb1` (88.8)

Song pages are at `https://suno.com/song/<full id>`. The full IDs are in each track's `SONG.md`.
