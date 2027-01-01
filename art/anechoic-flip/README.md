# ANECHOIC flip, and the first notes list

The first two pieces of the TikTok photo format trial (`.claude/skills/hook-lab/SKILL.md`, section 13). **Scheduled: the TOLL video on TikTok for Jan 7, 2027, on Instagram, Facebook and X for Jan 20, and the slides on X for Feb 4. Nothing is posted yet.**

## 1. The flip (slides finished)

| Slide | File | Line |
| --- | --- | --- |
| 1 | `ANECHOIC_flip_01_strike.png` | You kept explaining yourself. |
| 2 | `ANECHOIC_flip_02_still.png` | Then you let them be wrong about you. |

- **Caption:** You can live with being misunderstood.
- **Hashtags:** #NDCH #Stoicism #Solitude #SelfRespect #Discipline
- **First comment:** Who did you finally stop explaining yourself to?
- **Location:** Skellig Michael, Ireland. Monks built stone cells on a rock in the Atlantic and lived out of reach of everyone's opinion.
- **Alt text:** Two images of the same bronze bell on an iron chain against black, the NDCH emblem cast on its shoulder. In the first it swings hard, gold sparks flying where the clapper strikes the rim. In the second it hangs still.
- **AI label:** on.
- **Where:** the slides go on X; TikTok gets the video cut below. The TOLL video also goes on Instagram, Facebook and X (kit: `posts/artifacts/038_TOLL.json`), so 034's bell carousel should be kept well clear of Jan 20.
- **Wording, Astra 6.3, Dec 30, 2026:** slides 9.6 (first draft 8.2), first comment 9.6, caption 9.6. X reuses the caption and first comment word for word, with #Stoicism #Solitude.
- **Slides:** versions 1 to 3 (ChatGPT stills) got 6.5, 6.8 and 6.5 from Gemini, not approved. Versions 4 and 5 are one Blender bell in two poses: version 4 got 6.5, not approved, and version 5, the files here, fixes its one major finding. **Gemini gave version 5 an 8.5, approved (Dec 31, 2026).** Reports: `reviews/ANECHOIC_FLIP/`.

Art: `blender/bell.py` builds the bell, chain, clapper, sparks and light from code (Blender 5.3 as the `bpy` package, free, about 4 minutes a pose on 2 cores). The emblem is cut from the official flat mark in `assets/brand/flat/`. `make_flip.py` sets the type.

### The TikTok cut: `ANECHOIC_toll_ndch.mp4` (6.2 s)

The idea turns on sound, so TikTok gets a video. The bell tolls three times under line 1. At 3.3 s, where a fourth toll should land, the sound is cut dead and the picture cuts to a tighter shot of the bell hanging still. Line 2 lands at 4.0 s. Same words, caption, first comment and location as above. It does not count toward the photo format trial; the notes list does.

- `blender/toll.py` swings the slides' own bell (100 frames, about 40 s each on 2 cores). `make_toll.py` mixes the sound from real CC0 bell recordings (`audio/`), sets the type and encodes.
- Measured: H.264 1080x1920, CRF 16, -14.0 LUFS, peak -3.9 dBFS, 0 flashes.
- Plan review: `reviews/ANECHOIC_FLIP/toll-plan.md`. Video reviews: `toll-rounds.md` beside it.

## 2. The notes list (copy only, slides not made)

1. I need some time alone to get back on track.
2. **Leave behind:** The argument you keep replaying. The apology you're waiting for. The people who only call for favors. The need to explain every decision. The habit of checking who noticed. The guilt of saying no.
3. **Take with you:** Your mornings. A notebook and a pen. The book you never finished. A reason to get out of bed early. One goal you can name. The promise you made to yourself.

- **Caption:** Some things are easier to hear alone.
- **Astra 6.3, Dec 30, 2026:** 9.2 (first draft 7.3).

## Proposed slots (TikTok, not booked)

Thursdays with no TikTok post in the kits as of Dec 30: Jan 7 flip, Jan 21 notes list, Jan 28 second flip, Feb 4 second notes list. Jan 14 is left alone because 034's bell carousel is pencilled there on Instagram. Check the live schedulers first.

## Steps

- [x] Wording through Astra 6.3 (Dec 30, 2026)
- [x] Flip slides made (Dec 30, 2026)
- [x] Owner approved version 1 and the slot, on condition that Gemini approves (Dec 30, 2026)
- [x] Version 2 built from Gemini round 1 (Dec 30, 2026)
- [x] Gemini rounds 2 and 3 run: 6.8 and 6.5, not approved (Dec 30, 2026)
- [x] Owner chose the Blender rebuild and OK'd both dates: TikTok Jan 7, X Jan 21 (Dec 31, 2026)
- [x] Rebuilt in Blender, versions 4 and 5 (Dec 31, 2026)
- [x] Gemini verdict on version 5: 8.5, approved (owner ran it, Dec 31, 2026)
- [x] X booked: @ndch_vision, Thu Jan 21, 2027, 7:00 AM CT, both slides, alt text and Made with AI on (seen in X's scheduled list, Dec 31, 2026). X turns location off on scheduled posts
- [ ] X first reply at go-live
- [x] TikTok changed to a video; the owner left the call to the agent (Dec 31, 2026)
- [x] Video rendered (Dec 31, 2026)
- [x] Astra 6.3 on the video: 8.2, then 8.8 approved after the rebuild (Dec 31, 2026)
- [x] Gemini verdict on the finished video: 8.5, approved (owner ran it on version 4, Dec 31, 2026; 5.5 and 7.8 on earlier cuts)
- [x] Cover: TOLL, `assets/covers/TOLL_cover_vertical.jpg`, title Astra 6.3 9.4 (Dec 31, 2026). Rule: `docs/ARTIFACT_SHORTS.md`
- [x] TikTok booked: @ndchvision, Thu Jan 7, 2027, 7:00 AM CT, TOLL cover, location Skellig Michael Island, AI label on (seen in TikTok Studio's list, Dec 31, 2026)
- [x] Instagram and Facebook booked: TOLL video, Wed Jan 20, 2027, 7:00 AM CT, TOLL cover (seen in Meta's scheduled list, Dec 31, 2026). Owner said run both the video and the slides
- [x] X: video booked for Wed Jan 20, 2027, 7:00 AM CT, and the slides moved from Jan 21 to Thu Feb 4, 7:00 AM CT (both seen in X's scheduled list, Jan 1, 2027)
- [ ] TikTok first comment at go-live
- [ ] Notes list slides made
- [ ] First reading at 7 days
