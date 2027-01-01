# SONNARA '91: You filmed it (8 s, non-promotional)

Status: v5 (new second line), Dec 30, 2026. Owner approved the release Dec 30, 2026. **Scheduled** on TikTok @psychtrendz for Saturday, Jan 2, 2027, 7 PM CT (seen on the Posts page Dec 30, 2026). File: `../SONNARA91_You_Filmed_It_Home_Movie_v5.mp4`.

Real footage, no shirt, no product link, no pitch, no generated image. It replaces the "owner films photo prints" step in `../MEMORIES_THE_LAST_PHOTO.md`.

- **Footage:** "Saga of the Happy Wanderers", a color family road trip, 1957, Prelinger Archives, marked public domain: https://archive.org/details/Sagaofth1957 (`Sagaofth1957.mpeg`). Private people: keep to distant shots and backs. One man's face is visible for under a second in the leap; do not add the close shots of the family or the child.
- **Music:** free ACE-Step lane, release `free-sonnara-home-movie-bed`, take 2. Projector, surf, shutter and whoosh are synthesised in `mix.py`.
- **Master:** 1080x1920, 30 fps, 20 Mbps, -13.7 LUFS, peak -2.0 dBFS.

## Words (Astra 6.3, Dec 30, 2026)

| Where | Line | Score |
|---|---|---|
| On screen | You filmed it. / You couldn't watch it yet. | 9.6 |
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

## Version B: the Los Angeles family (v3, Dec 30, 2026)

Status: owner approved the release Dec 30, 2026. **Scheduled** on TikTok @psychtrendz for Tuesday, Jan 5, 2027, 7 PM CT (seen on the Posts page Dec 30, 2026). Hold lifted: after reading the rights point below, the owner chose on Dec 30, 2026 to run it. Take it down if the family or the archive objects. The MP4 stays out of this public repo.

- **Footage:** Home Movie 003791, Los Angeles, 1958 to 1960, Prelinger Archives: https://archive.org/details/201047_Home_Movie_003791
- **Rights:** the page lists no license. The Internet Archive says Prelinger films are reusable under the license shown on each film's page, "if any" (https://help.archive.org/help/prelinger-archive/). Prelinger's own 2002 FAQ says no permission or payment is needed to reuse what is on the Internet Archive (https://www.panix.com/~footage/lcfaq.html), but it predates this 2024 upload and does not address commercial use. This is not confirmed as cleared. Version A's film is marked public domain.
- **People:** a private family. A boy's face is clear in the opening and closing shots, and two more children are seen from behind.
- **Words:** identical to version A, so the Astra 6.3 approval of those lines carries over. Astra has not seen this cut.
- **v3:** v2 with the new second line. Picture edit and sound unchanged. Not re-scored by Gemini.
- **Master:** 1080x1920, 30 fps, 8.0 s, -13.9 LUFS, peak -1.6 dBFS.

| Cut | Gemini 4 Neon | Main faults |
|---|---|---|
| v1 | 7.8, "post it" | Car shot stalls on the white trunk, loop jump-cuts, throw too short, second line on the plate |
| v2 | 9.0, "post it as is" | Two minor: the first frames of the car shot still show the trunk; the ball crosses the top of the first line |

v2 path to a 9, asked and applied: car shot cut to 2.0 s, throw lengthened to 1.6 s, second line moved to the rear glass. For the loop, Gemini asked for a stronger flare; the better fix was to split one continuous take across the seam, so the last frame runs into the first with no cut.

**Lesson:** when a take is long enough, open the video in the middle of it and end on its beginning. The loop then has no cut to hide.

Rebuild: extract the film frames into `hb/`, run `cut_b.py`, `mix_b.py`, then `fin_b.sh`.

## Wording change, both versions (Dec 30, 2026)

The owner read "Then you hoped it came out" and asked: hoped what came out? Astra 6.3 re-scored that line 6.5 for clarity and picked "You couldn't watch it yet" (9.6). Neither new export (A v5, B v3) has been re-scored by Gemini.

- **Period check:** both archive pages list Kodachrome movie film, which had to be developed at a lab before it could be projected.
- **Do not say "weeks".** Astra found a 1959 newspaper ad offering 24-hour Kodachrome movie processing and no reliable average wait. "Waited" or "yet" is safe.
- **Lesson:** a line that depends on an old saying needs a cold read by someone who never lived it, before the render.

## Covers (Dec 30, 2026)

One template for both, built by `covers.py`: SONNARA charcoal, film sprocket holes on the left, one still from the video, "YOU FILMED IT." in Anton, the SONNARA '91 wordmark. 1080x1920, with the photo, title and logo inside TikTok's 3:4 profile crop. Reuse this layout for later home movie posts.

- Version A: `../SONNARA91_You_Filmed_It_Cover_A.png`. Version B's cover stays out of this public repo, like its video.
- The default cover on A was a washed-out flare frame. Always set one.

TikTok's music and content checks: no issues on either. No product link on either. Dec 17 video set to Only me on Dec 30, 2026.

Still to do: first comment on each when it goes live; compare results on Jan 8, 2027.
