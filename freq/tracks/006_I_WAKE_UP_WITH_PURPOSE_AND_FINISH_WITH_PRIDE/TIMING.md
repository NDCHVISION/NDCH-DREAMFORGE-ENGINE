# FREQ 006 · measured timing

Measured Dec 22, 2026 from the owner's WAV (48 kHz stereo, 194.4 s, -14.3 LUFS, sample peak -3.1 dBFS).

- **Tempo 120 BPM.** 349 tracked beats fit a constant grid within 0.03 s. Beat 0.500 s, bar 2.000 s, 48 frames at 24 fps.
- **Bars start on even seconds** (measured 0.04 s or less before them). Cut on frame 48 x bar.
- **Sections run in 16 s blocks from 0:18.** The section notes in `lyrics.txt` are Suno prompts, not what the music does.

| Time | What the music does |
| --- | --- |
| 0:00 | Sparse opening, first sound about 0:01 |
| 0:18 | Drums enter |
| 0:48.4 to 0:50 | Bass drops out |
| 0:50 | Drop 1: bass jumps, loudest change in the song |
| 1:04.4 to 1:06 | Short dip, back at 1:06 |
| 1:20.4 to 1:22 | Short dip, back at 1:22 |
| 1:34 to 1:38 | Bass falls away |
| 1:38 to 1:54 | Quiet break |
| 1:54 | Bass returns |
| 2:10 | Beat and hats rebuild |
| 2:22 to 2:26 | Dip |
| 2:26 | Final hook, full |
| 2:38 to 2:42 | Dip |
| 2:42 to 2:54 | Peak |
| 2:58 to 3:14 | Outro, near silent, bass touches about every 4 s |

**Lyrics:** one title line per bar in most of the song; "purpose" lands about 0.1 s before the bar. The first machine
transcript missed 1:03 to 1:33 and one stretch at 0:23 to 0:31, and `lyrics.txt` has more lines than the song sings in the
opening. Run `scripts/songmap` and check by ear before captions are made.

## What is sung, bar by bar (checked Dec 28, 2026)

Vocal isolated with demucs, each bar compared with clearly sung bars, then words aligned with Whisper medium.en. This replaces the earlier guess and the note above about 1:03 to 1:33.

- **Title line** on bars 0:02, 0:06, 0:10, 0:14, 0:18 to 0:22, 0:26 to 0:46, 0:50 to 1:02, 1:06 to 1:18, 1:22 to 1:52, 1:56 to 2:06, 2:10 to 2:22, 2:26 to 2:38, then every other bar: 2:42, 2:46, 2:50, 2:54, 3:02, 3:06, 3:10.
- **Tag lines:** 0:24 Wake, rise / Purpose on. 0:48 Finish proud / Start, end. 1:04 Start, end / Wake, rise. 1:20 Wake, rise / Purpose on. 1:54 Wake, rise. 2:08, 2:24, 2:40 and 3:12 Finish proud / Start, end. 2:56 Finish proud / Wake, rise (quiet; least certain, check by ear).
- `lyrics.txt` is what is sung. `lyrics_sheet_as_written.txt` is the Suno sheet.
- **Cuts (24 fps frames):** Short 3099, 864 frames, 36.0 s (recut Dec 31 after Gemini): sound runs 2:09.1 to 2:45.1, the picture is the whole day in shots of two seconds or less, dark street to finish line, and it hard-cuts back to the street on the bar. Build: `--start 3099 --frames 864 --open 651 --melt 3384 --swap 3120:432:48,3168:1248:48,3216:1872:48,3264:1776:24,3288:2088:24:135:42,3312:2016:48,3360:2256:24:170:62,3384:3096:24,3408:2352:48,3456:2544:48,3552:3552:48:170:43:50,3792:3792:48:190:62:85`, then -0.9 dB. cut3m from frame 411.
- **Flashing (rule 46, Dec 31):** the vertical side view of the stairs (E2, 1:10 to 1:14) measures 4.5 flashes a second, dark legs over pale stone. Do not use it. The Short climbs with E4 and E3 instead; the cut3m carries `--swap 1680:1920:48,1728:1632:48:170:45` over those four seconds. The widescreen E2 passes (film peak 2.5).
- **Full film, as built (Dec 31):** two joined parts, `--start 0 --frames 2352 --swap 1392:3312:48` and `--start 2352 --frames 2314 --cont --swap 2448:1056:48,3408:2400:48:135:60:40,3456:2592:48:140:47:52`. Reframes are in `REF` in edit_final.py.
- **The sitting shot (J1, 2:22 to 2:26) is out of every cut (owner, Dec 31: he looked sullen).** He stands over the stadium and looks out at Athens instead. cut3m: `3408:2352:48,3456:2544:48`. Hook: `3456:2544:48`.
