# SONNARA '91: You filmed it (8 s, non-promotional)

Status: v4, Dec 30, 2026. Not posted: waiting on the owner's yes. File: `../SONNARA91_You_Filmed_It_Home_Movie_v4.mp4`.

Real footage, no shirt, no product link, no pitch, no generated image. It replaces the "owner films photo prints" step in `../MEMORIES_THE_LAST_PHOTO.md`.

- **Footage:** "Saga of the Happy Wanderers", a color family road trip, 1957, Prelinger Archives, marked public domain: https://archive.org/details/Sagaofth1957 (`Sagaofth1957.mpeg`). Private people: keep to distant shots and backs. One man's face is visible for under a second in the leap; do not add the close shots of the family or the child.
- **Music:** free ACE-Step lane, release `free-sonnara-home-movie-bed`, take 2. Projector, surf, shutter and whoosh are synthesised in `mix.py`.
- **Master:** 1080x1920, 30 fps, 20 Mbps, -13.7 LUFS, peak -2.0 dBFS.

## Words (Astra 6.3, Dec 30, 2026)

| Where | Line | Score |
|---|---|---|
| On screen | You filmed it. / Then you hoped it came out. | 9.3 |
| Caption | We used to live whole lives offline. #SONNARA91 #Nostalgia #HomeMovies #1950s #BeforeTheInternet | approved |
| First comment | Who was always behind the camera in your family? | 9.5 |

Rejected: "Who remembers waiting a week to see a picture?" / "Some memories were just ours." (6), and Gemini's three pairs (5 to 8).

## Gemini, three rounds (Dec 30, 2026)

| Cut | Overall | Main faults |
|---|---|---|
| v1 | 5.5 | Slow middle, weak loop, gold type, quiet effects |
| v2 | 6.0 | Words, beach hold, loop |
| v3 | 7.2, "post it" | Minor only: loop bridge, effects under the piano, seawall hold |
| v4 | not re-scored (round cap) | The three v3 notes applied: stronger film flare across the loop, piano down and effects up, seawall cut to 1.2 s |

## Lesson

`ffmpeg -ss` on this MPEG-PS file repeats a frozen first frame for up to 0.7 s. v1 and v2 both had it at the start of every shot. Seek 3 s early and `trim`, then check that no two frames in a shot are identical (`cut.py` prints the longest hold).

Rebuild: put the mpeg (as `saga.mpeg`) and music take (as `t2.wav`) beside the scripts, run `cut.py`, then `mix.py`, then level to -14 LUFS.
