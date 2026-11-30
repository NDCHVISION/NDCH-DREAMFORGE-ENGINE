# REALMS 002B · SOVEREIGN ("I Belong to Myself")

> **Release slot 002B: the second Sovereign song.** The owner is releasing two Sovereign songs. This one posts after 002 and before 003. Every title card, file and caption says 002B. See `realms/README.md` → Release order.

> **Binaural:** Core Reboot · L 246.942 Hz / R 254.772 Hz · 7.83 Hz beat (theta) · bed 18 LU under the song · headphones only

## The take

| | |
| --- | --- |
| Suno take | [`159e6d2d-9004-4ecc-8bf9-7e45dd61ce65`](https://suno.com/song/159e6d2d-9004-4ecc-8bf9-7e45dd61ce65) |
| Title in Suno | CHATGPT SOVEREIGN REALM. The owner chose it on 2026-11-29 as a second Sovereign release, alongside 002 (PERP take `e645755b`, in `../002_SOVEREIGN`). |
| File | `songs/sovereign_159e6d2d_7m05.flac`: lossless FLAC of the Suno WAV, 48 kHz, 16-bit stereo. Its decoded PCM matches the WAV exactly (md5 `20c8080a…`). |
| Length | 7:04.8 |
| Loudness | -15.7 LUFS, LRA 5.7, peak -2.9 dBFS |
| Tempo / key | 78 BPM (style text); detected D major (the style asks for Dorian harmonies) |
| Score | 78.9 / 100: 89% of the lyrics heard, hook lands, no dropouts. It loses points for length and for its ending. |
| Flavor | 0.54, among the highest in the series |

The lyric sheet is in `lyrics.txt` and the Suno style text is in `style.txt`. They are the ChatGPT package, which differs from the Perplexity one.

The hook is "I belong to myself / … / My mind is my own, my time is my own".

## Known issue: the take is cut off at the end

Suno stopped at 7:05, in the middle of the post-chorus. The last sung words are "Sovereign… the ocean—" (7:01). The rest of the post-chorus and the whole outro on the lyric sheet were never sung.

- **Every version must end with a fade,** so the cut-off is not heard. See `DUET_ORDERS.md`.
- **Captions stop at the final chorus.** Do not caption lyrics that are not in the audio.

## Binaural bed: Core Reboot (chosen 2026-11-29)

**Protocol: Core Reboot.** Left 246.942 Hz, right 254.772 Hz, a 7.83 Hz beat, mixed 18 LU under the song. The owner approved Core Reboot for Sovereign, and it was run on this take too.

- **Why this protocol.** Core Reboot's listed effect is "calm responsiveness and listening" (see `lib/binaural.ts`). This lyric says it directly: "I can listen before speaking", "I listen with care", "I choose my response".
- **Key lock.** The song's key was detected as D major, so the 250 Hz base was moved to B3 (246.942 Hz), a note in the scale. These are the same tones as 002.
- **Trial result (2026-11-29).** Every check passed:
  - tones exact
  - right tone in the left ear at -161 dB, so the ears stay separate
  - mix = song + bed
  - bed at -33.7 LUFS
  - song loudness kept (-15.7 LUFS)
  - true peak -2.8 dBTP

  The full report is in `binaural_corereboot.report.json`.

Rebuild the mix and rename it with the label stem:

```sh
npm run freq:binaural -- --protocol "Core Reboot" realms/tracks/002B_SOVEREIGN/songs/sovereign_159e6d2d_7m05.flac --out renders/realms
mv renders/realms/TEST_Core_Reboot_binaural.wav renders/realms/REALMS_002B_SOVEREIGN_CoreReboot_L246.9-R254.8Hz_7.83Hz-theta_binaural.wav
```

## Notes for Duet

- **Render orders:** see `DUET_ORDERS.md`.
- **Copy:** no promises and no posting-cadence claims. No health-claim words. Use 💪 instead of heart emojis. Add hashtags wherever the platform allows. Name the bed: "Core Reboot binaural · 7.83 Hz theta · best with headphones."
