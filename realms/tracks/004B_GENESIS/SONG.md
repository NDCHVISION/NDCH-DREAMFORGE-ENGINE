# REALMS 004B · GENESIS (second Genesis song, "Begin Again")

> **Release slot 004B.** The owner assigned this take on 2026-12-09: it was titled "003 PERP ADV INFINITE MIND REALM" in Suno, but it sings the Genesis lyric ("Begin again, begin again / I am allowed to start"), so it is a Genesis take, not Infinite Mind. Genesis already has its 004 song (`../004_GENESIS`), so this one is 004B. It posts after 004 and before 005. Every title card, file and caption says 004B. See `realms/README.md` → Release order.

## The take

| | |
| --- | --- |
| Suno take | [`f4730f9a-cd93-4559-9438-9feb8058a589`](https://suno.com/song/f4730f9a-cd93-4559-9438-9feb8058a589) |
| Title in Suno | 003 PERP ADV INFINITE MIND REALM (a mislabel; the lyric is Genesis) |
| Made | 2026-11-28, v6 |
| File | `songs/genesis_f4730f9a_3m58.flac`: lossless FLAC of the Suno WAV, 48 kHz, 16-bit stereo. Its decoded PCM matches the WAV exactly (md5 `4be186dd…`). |
| Length | 3:58.0 |
| Loudness | -15.9 LUFS, peak -3.2 dBFS |

The lyric sheet is in `lyrics.txt`. The Suno page shows only the Advanced package's exclude list in its style field ("orchestral swell, cinematic trailer, epic drums, EDM drop, dubstep, …"), so no style text is kept here.

## Status

Song archived. No song map, picture or post kit yet.

**Binaural: DreamForge, like 004** (2026-12-09). The song is in G minor, so the 285 Hz base is locked to D4: L 293.665 Hz / R 302.665 Hz, 9 Hz beat, bed 18 LU under the song. Every check passed (tones exact, ears separate at -163 dB, mix = song + bed, bed -33.9 LUFS, song kept at -15.9 LUFS, true peak -3.0 dBTP); the report is `binaural_dreamforge.report.json`. Rebuild:

```sh
npm run freq:binaural -- --protocol DreamForge realms/tracks/004B_GENESIS/songs/genesis_f4730f9a_3m58.flac --out renders/realms
mv renders/realms/TEST_DreamForge_binaural.wav renders/realms/REALMS_004B_GENESIS_DreamForge_L293.7-R302.7Hz_9Hz-alpha_binaural.wav
```
