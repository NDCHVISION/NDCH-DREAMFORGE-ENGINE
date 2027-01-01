# Tolliver Shafts (fictional brand): 16 s comedy sample

Portfolio sample. Stills prompts approved by the owner 2026-12-31 (4 stills, about 32 credits). No video approved yet.

| Time | On screen | Heard |
|---|---|---|
| 0-3 | Denise, deadpan, slow push-in | Ray (off camera): That duck was there on purpose. |
| 3-6 | A duck on the hood, staring in | Ray: Bad greens. Wind. Then he looks right at me. |
| 6-7.5 | Denise glances toward the back seat | Silence |
| 7.5-11 | Ray's driver, belted into the back seat | 1.5 s silence, then Denise: Maybe it's the shaft. |
| 11-13 | Ray's eyes in the rearview mirror, one blink | Silence |
| 13-16 | End card: TOLLIVER SHAFTS. Run out of excuses. | Ray, quietly: He knew what he was doing. |

Stills plan: `reels/express/stills/SPEC_TOLLIVER_SHAFTS.json`

## Stills status (2026-12-31)

- Runway gen4_image set (32 credits) rejected: camera outside the car, an iron instead of a driver, no belt, no mirror.
- Picks came from the free lane (`image-zimage`, releases `free-tolliver-stills` and `free-tolliver-stills-2`): denise seed 27, duck seed 5, driver seed 88, mirror seed 42. 0 credits.
- Edited by hand: seat belt moved in front of the shaft, crops tightened, stray teal sky warmed.
- Final stills are in `stills/`. Awaiting owner approval; no video made.
- Lesson: say where the camera sits first ("taken from the back seat, looking forward"). Naming the wrong thing to avoid was not needed.
- Denise recast at about 50 (owner read the first pair as father and daughter). New pick: release `free-tolliver-denise`, denise A, seed 51. 0 credits.
- Lesson: check that two people on screen read as the relationship in the script before showing them; ages do most of that.

## Clips status (2026-12-31)

- All four clips came from the free lane (`video-wan`), 0 Runway credits. Picks: denise take 1 (0 to 3 s), duck take 1 (0 to 3 s), mirror take 2 (0 to 2 s) from release `free-tolliver-clips`; glance seed 77 take 1 (frames 3 to 27) from `free-tolliver-clips-2`.
- Upscaled from 480x832 with Real-ESRGAN general x4v3 blended 55/45 with bicubic (`build/upscale.py`), interpolated 16 to 24 fps, cut with `build/cut.py`.
- Lesson: name the side of the frame for a head turn ("toward the right side of the frame, middle of the car"). "Toward the back seat" sent her to the window.
- Lesson: this model drifts after about 3 seconds (light shifts, hands appear), so plan shots of 3 seconds or less.
- Left to do: two voices, final sound, Gemini and Astra review of the full cut, 6 second and 4:5 versions.
