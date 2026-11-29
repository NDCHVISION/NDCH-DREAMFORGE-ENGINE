# REALMS 002 · SOVEREIGN ("I Am Sovereign")

> **Release slot 002.** Produced ahead of its turn. Do not post until 001 is released. Every title card, file and caption says 002. See `realms/README.md` → Release order.

> **Binaural:** Core Reboot · L 246.942 Hz / R 254.772 Hz · 7.83 Hz beat (theta) · bed 18 LU under the song · headphones only

## The take

| | |
| --- | --- |
| Suno take | [`e645755b-eb1c-4e9e-a530-9f4b7e3f182a`](https://suno.com/song/e645755b-eb1c-4e9e-a530-9f4b7e3f182a) |
| Title in Suno | PERP SOVEREIGN REALM. Owner's pick, 2026-11-29: "PERP 1", chosen over the scorer's suggestion of `6cd7c095`. |
| File | `songs/sovereign_e645755b_5m23.flac`: lossless FLAC of the Suno WAV, 48 kHz, 16-bit stereo. Its decoded PCM matches the WAV exactly (md5 `57abbbf0…`). |
| Length | 5:23.2 |
| Loudness | -15.1 LUFS, LRA 8.7, peak -2.6 dBFS |
| Tempo / key | 68 BPM; detected A minor (the style text asks for a D Dorian cello drone, which uses the same notes) |
| Score | 85.8 / 100: 96% of the lyrics heard, hook lands, 0.4 s of total dropout, soft ending (-9.7 dB tail) |
| Flavor | 0.43 |

The lyric sheet is in `lyrics.txt` and the Suno style text is in `style.txt`.

The hook is "I am sovereign in my own house / Quiet hands and a steady mind".

Of the 12 takes (6 Perplexity, 6 ChatGPT), the ChatGPT ones ran 7:03–7:19, too long for the series.

## Binaural bed: Core Reboot (chosen 2026-11-29)

**Protocol: Core Reboot.** Left 246.942 Hz, right 254.772 Hz, a 7.83 Hz beat, mixed 18 LU under the song. The owner approved it.

- **Why this protocol.** The song is about steadiness and release ("I do not chase it", "breathe in, slow", "what is not, I let it go"), Core Reboot's listed effect is "calm responsiveness and listening" (see `lib/binaural.ts`), the steady, responsive state the song describes. The slow theta beat sits under the 68 BPM heartbeat pulse. It also gives the series range, since Genesis uses DreamForge.
- **Key lock.** The song's key was detected as A minor, so the 250 Hz base was moved to B3 (246.942 Hz), a note in the scale. That is why the tones differ slightly from the protocol's nominal 250 / 257.83 Hz.
- **DreamForge** (L 293.7 / R 302.7 Hz, 9 Hz) was also trialled and passed every check. It was not chosen.
- **Trial result (2026-11-29).** Every check passed:
  - tones exact
  - right tone in the left ear at -163 dB, so the ears stay separate
  - mix = song + bed
  - bed at -33.1 LUFS
  - song loudness kept (-15.1 → -15.0 LUFS)
  - true peak -2.6 dBTP

  The full report is in `binaural_corereboot.report.json`.

Rebuild the mix and rename it with the label stem:

```sh
npm run freq:binaural -- --protocol "Core Reboot" realms/tracks/002_SOVEREIGN/songs/sovereign_e645755b_5m23.flac --out renders/realms
mv renders/realms/TEST_Core_Reboot_binaural.wav renders/realms/REALMS_002_SOVEREIGN_CoreReboot_L246.9-R254.8Hz_7.83Hz-theta_binaural.wav
```

## Notes for Duet

- **Render orders:** see `DUET_ORDERS.md`.
- **Copy:** no promises and no posting-cadence claims. No health-claim words. Use 💪 instead of heart emojis. Add hashtags wherever the platform allows. Name the bed: "Core Reboot binaural · 7.83 Hz theta · best with headphones."
