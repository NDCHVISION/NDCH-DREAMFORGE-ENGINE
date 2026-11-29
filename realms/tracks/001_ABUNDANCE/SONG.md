# REALMS 001 · ABUNDANCE ("This Is Abundance")

> **Release slot 001: the series opener and the next to release.** Every title card, file and caption says 001.

> **Binaural:** DreamForge · L 293.665 Hz / R 302.665 Hz · 9 Hz beat (alpha) · bed 18 LU under the song · headphones only

## The take

| | |
| --- | --- |
| Suno take | [`aade0467-0a42-467b-ae5b-972260182a02`](https://suno.com/song/aade0467-0a42-467b-ae5b-972260182a02) |
| Title in Suno | PERP ABUNDANCE REALM. The owner's favourite, confirmed 2026-11-29 over his ChatGPT favourite `a8a2c9d0`. That take scored 73.4: only 59% of the lyrics heard, and 7:13 long. |
| File | `songs/abundance_aade0467_4m58.flac`: lossless FLAC of the Suno WAV, 48 kHz, 16-bit stereo. Its decoded PCM matches the WAV exactly (md5 `32246f19…`). |
| Length | 4:58.3 |
| Loudness | -15.7 LUFS, LRA 8.7, peak -3.0 dBFS |
| Tempo / key | about 90 BPM; detected A# major. The style text asks for D Lydian, with a whole-step key change in the final chorus. |
| Score | **90.4 / 100**, the highest lead pick in the series: 99% of the lyrics heard, hook lands, clean fade (-21 dB tail) |
| Flavor | 0.43 |

The lyric sheet is in `lyrics.txt` and the Suno style text is in `style.txt`.

The hook is "This is abundance, an open room / … / I keep the books and I ring the bell".

## Binaural bed: DreamForge (chosen 2026-11-29)

**Protocol: DreamForge.** Left 293.665 Hz, right 302.665 Hz, a 9 Hz beat, mixed 18 LU under the song. The owner approved it.

- **Why this protocol.** DreamForge's listed effect is "creativity and emotional resonance". The song is about making and building value ("I make my value, I tend it well", seeds, a ledger, a greenhouse at dawn). The 9 Hz alpha beat also suits elegant chamber-soul at about 90 BPM.
- **NeuroBlade** (L 349.2 / R 365.2 Hz, 16 Hz, "persuasive power and verbal speed") fits the "name a fair price" line. It passed every check too, but its 16 Hz beat sounds busy under harp and strings.
- **Key lock.** The song's key was detected as A# major, so the 285 Hz base was moved to D4 (293.665 Hz), a note in the scale.
- **Trial result (2026-11-29).** Every check passed:
  - tones exact
  - right tone in the left ear at -169 dB, so the ears stay separate
  - mix = song + bed
  - bed at -33.7 LUFS
  - song loudness kept (-15.7 LUFS)
  - true peak -2.8 dBTP

  The full report is in `binaural_dreamforge.report.json`.

Rebuild the mix and rename it with the label stem:

```sh
npm run freq:binaural -- --protocol DreamForge realms/tracks/001_ABUNDANCE/songs/abundance_aade0467_4m58.flac --out renders/realms
mv renders/realms/TEST_DreamForge_binaural.wav renders/realms/REALMS_001_ABUNDANCE_DreamForge_L293.7-R302.7Hz_9Hz-alpha_binaural.wav
```

## Notes for Duet

- **Render orders:** see `DUET_ORDERS.md`.
- **Copy:** no promises and no posting-cadence claims. No health-claim words, and no money or income claims: this is a song about how abundance feels, not financial advice. Use 💪 instead of heart emojis. Add hashtags wherever the platform allows. Name the bed: "DreamForge binaural · 9 Hz alpha · best with headphones."
