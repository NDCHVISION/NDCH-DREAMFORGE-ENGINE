# FREQ 004 · I TAKE CARE OF MYSELF: source song

One Suno take, uploaded 2026-12-02. It's the take named for 004 in `freq/CALENDAR.md` (Suno `ce3b7230`).

| File | Original upload | Length | Loudness | True peak | Key (engine) |
| --- | --- | --- | --- | --- | --- |
| `songs/i_take_care_of_myself_take_ce3b7230_3m45.flac` | `I_Take_Care_of_Myself.wav` | 3:45.6 | -13.2 LUFS, LRA 7.9 | -2.5 dBFS sample peak (-2.3 dBTP in the binaural mix) | E major |

The original is a 48 kHz, 16-bit stereo WAV. It's stored here as FLAC, which is lossless: the decoded PCM matches the WAV exactly (md5 `efbbd731…`). The binaural tool reads FLAC directly:

```sh
npm run freq:binaural -- 004 freq/tracks/004_I_TAKE_CARE_OF_MYSELF/songs/i_take_care_of_myself_take_ce3b7230_3m45.flac
```

## Binaural check

Run with the post kit's protocol, **Core Reboot** (250 Hz base, 7.83 Hz beat). Key lock moved the base to B3 to fit E major, giving **246.942 Hz left / 254.772 Hz right**. Every check passed: tones exact, ears separate, mix = song + bed, bed 18 LU under, song loudness kept (-13.2 LUFS), headroom fine (true peak -2.3 dBTP). Report: `FREQ_004_I_TAKE_CARE_OF_MYSELF_binaural.report.json`.

## Still to do for the release (Fri Dec 11, 7:00 AM CT)

- ~~Add `lyrics.txt`~~ Done: `lyrics.txt` holds the 200 sung lines; the full sheet with its section tags is `songs/lyrics_sheet_as_written.txt`. The sung line is "I look after myself." (the title stays I TAKE CARE OF MYSELF).
- The song runs over 3:00, so the vertical cut needs `--cut3m-start` to still end on the outro.
- Render at 10 Mbps or more (or CRF ≤18), then run `npm run freq:qc -- 004 …` on the exact upload files. Post only on READY.
- Render and QC done by Tue Dec 8.
