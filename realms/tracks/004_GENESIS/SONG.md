# REALMS 004 · GENESIS ("Begin Again")

> **Release slot 004.** Produced ahead of its turn. Do not post until 001, 002 and 003 are released. Every title card, file and caption says 004. See `realms/README.md` → Release order.

> **Binaural:** DreamForge · L 285 Hz / R 294 Hz · 9 Hz beat (alpha, "Alpha Lift") · bed 18 LU under the song · headphones only

This is the first REALMS song handed to Duet, made early as a pilot. It releases in slot 004, after Abundance, Sovereign and Infinite Mind.

## The take

| | |
| --- | --- |
| Suno take | [`5ddb2136-c88d-47be-8ccc-cad5d6582c2d`](https://suno.com/song/5ddb2136-c88d-47be-8ccc-cad5d6582c2d) |
| Title in Suno | PERP ADV GENESIS REALM |
| Made | 2026-11-28, v6, Advanced, Max Mode, Variety Normal, Weirdness 40, Style Influence 70, male vocal |
| File | `songs/genesis_5ddb2136_3m27.flac`: lossless FLAC of the Suno WAV (48 kHz, 16-bit stereo). Its decoded PCM matches the WAV exactly (md5 `20673cb0…`). |
| Length | 3:26.8 |
| Loudness | -15.3 LUFS, LRA 6.3, true peak -3.1 dBFS |
| Tempo | about 104 BPM |
| Score | 87.9 / 100: 89% of the lyrics heard, hook lands, no dropouts, ends softly (-13.9 dB tail) |
| Flavor | 0.42, the most arrangement movement of the clear Genesis takes |

The lyric sheet is in `lyrics.txt` and the Suno style text is in `style.txt`.

The hook is "Begin again, begin again / I am allowed to start".

## Binaural bed: DreamForge (chosen 2026-11-29)

**Protocol: DreamForge.** Left 285 Hz, right 294 Hz, a 9 Hz beat, mixed 18 LU under the song. The owner approved it.

- **Why this protocol.** The song's core lines ("I am allowed to start", "I can be a beginner and still be whole") are about starting to make something new. DreamForge's listed effect is "creativity and emotional resonance" (see `lib/binaural.ts`), which fits. Its slow 9 Hz beat also settles under the relaxed 104 BPM groove. NeuroBlade (16 Hz) was tried as well and passed, but it sounds busier on this track, which suits NeuroBlade's listed effect, "persuasive power and verbal speed", better than this song.
- **Key lock.** The detector couldn't settle on a key (D# major vs A# major, margin 0.01), so the protocol base of 285 Hz was kept.
- **Trial result (2026-11-29).** Every check passed:
  - tones exact, beat 9 Hz
  - right tone in the left ear at -220 dB, so the ears stay separate
  - mix = song + bed
  - bed at -33.3 LUFS
  - song loudness unchanged at -15.3 LUFS
  - true peak -3.2 dBTP

  The full report is in `binaural_dreamforge.report.json`.

Rebuild the mix for the release, since the bed is generated the same way every time. Then rename the output so the protocol and the frequencies are in the file name:

```sh
npm run freq:binaural -- --protocol DreamForge realms/tracks/004_GENESIS/songs/genesis_5ddb2136_3m27.flac --out renders/realms
mv renders/realms/TEST_DreamForge_binaural.wav renders/realms/REALMS_004_GENESIS_DreamForge_L285-R294Hz_9Hz-alpha_binaural.wav
```

There is no `posts/` file for REALMS yet. When one is created, record the protocol there as `"binaural": { "protocol": "DreamForge" }`, and the copy must include a headphones line (for example "Best with headphones.").

## Notes for Duet

- **Render v2 orders:** see `DUET_ORDERS.md` (review of render v1, 2026-11-29).

- **Master audio.** This is the master: a FLAC of the Suno WAV, the owner's chosen take. The binaural tool reads FLAC directly.
- **Length.** The song runs 3:27, so the Short, Reels and TikTok versions need an under-3:00 cut. The bridge (nearly a cappella) and the final chorus (where the missing beat lands) are the parts to keep.
- **Captions.** `lyrics.txt` is the sheet as written, including the section tags. The sung text drops the tags.
- **Copy.** No promises and no posting-cadence claims. No health-claim words. Use 💪 instead of heart emojis. Add hashtags wherever the platform allows.
- **Series context.** See `../../README.md` for the pipeline and the picks for the other realms.
