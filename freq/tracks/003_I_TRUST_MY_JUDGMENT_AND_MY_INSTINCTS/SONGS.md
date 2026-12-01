# FREQ 003 · I TRUST MY JUDGMENT AND MY INSTINCTS: source song

One Suno take, uploaded 2026-12-01. It's the take named in `posts/freq/003_I_TRUST_MY_JUDGMENT_AND_MY_INSTINCTS.json` (Suno `914ea1c7-2db7-4334-900a-4425845e4496`).

| File | Original upload | Length | Loudness | True peak | Key (engine) |
| --- | --- | --- | --- | --- | --- |
| `songs/i_trust_my_judgment_take_914ea1c7_3m21.flac` | `I_Trust_My_Judgment_and_My_Instincts.wav` | 3:21.2 | -15.8 LUFS, LRA 6.5 | -3.3 dBTP | A major |

The original is a 48 kHz, 16-bit stereo WAV. It's stored here as FLAC, which is lossless: the decoded PCM matches the WAV exactly (md5 `dfd39f4e…`). The binaural tool reads FLAC directly:

```sh
npm run freq:binaural -- 003 freq/tracks/003_I_TRUST_MY_JUDGMENT_AND_MY_INSTINCTS/songs/i_trust_my_judgment_take_914ea1c7_3m21.flac
```

## Binaural check

Run with the post kit's protocol, **DreamForge** (285 Hz base, 9 Hz beat). Key lock moved the base to C#4 to fit A major, giving **277.183 Hz left / 286.183 Hz right**. Every check passed: tones exact, ears separate, mix = song + bed, bed 18 LU under, song loudness kept, headroom fine (true peak -3.0 dBTP).

## Still to do for the release (Dec 7)

- Add `lyrics.txt` from the original lyric sheet before captioning (see `../README.md`).
- The song runs over 3:00, so the vertical cut needs `--cut3m-start` to still end on the outro, as for 002.
- Render, then run `npm run freq:qc -- 003 …` on the exact upload files. Post only on READY.
