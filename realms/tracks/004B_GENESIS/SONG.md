# REALMS 004B · GENESIS ("Begin Again", second song)

> **Release slot 004B: the second Genesis song.** It posts right after 004 and before 005. Every title card, file and caption says 004B. See `realms/README.md` → Release order.

> **Binaural:** DreamForge · L 293.665 Hz / R 302.665 Hz · 9 Hz beat (alpha) · bed 18 LU under the song · headphones only

## The take

| | |
| --- | --- |
| Title in Suno | PERP ADV INFINITE MIND REALM. It was made in the Infinite Mind Create, but it sings the **Genesis** lyric sheet word for word (checked by speech-to-text on 2026-12-09). It is not an Infinite Mind song. |
| Chosen | 2026-12-09, by the owner ("love that version"), as a second Genesis release alongside 004 (take `5ddb2136`, in `../004_GENESIS`). |
| Suno take ID | not recorded yet; add it when known |
| File | `songs/genesis_infinite-mind-create_3m58.flac`: lossless FLAC of the Suno WAV, 48 kHz, 16-bit stereo. Its decoded PCM matches the WAV exactly (md5 `4be186dd…`). |
| Length | 3:58.0 (004 is 3:26.8) |
| Loudness | -15.9 LUFS, LRA 7.6, true peak -3.2 dBFS |
| Key | detected G minor |
| Dropouts | none after the 1 s intro |
| Ending | a real fade (about -49 dB in the last half-second), not a cut-off |

The lyric sheet is in `lyrics.txt` (the same sheet as 004). The style text for this take is not recorded yet: it came from the Infinite Mind Create, so it may not match `../004_GENESIS/style.txt`. Add the take's own style text as `style.txt` when known.

The hook is "Begin again, begin again / I am allowed to start".

## Binaural bed: DreamForge (same protocol as 004)

The owner picked DreamForge for Genesis on 2026-11-29; this take keeps it so both Genesis songs match. The song's key is G minor, so the 285 Hz base was locked to D4 (293.665 Hz), a note in the scale. (004 kept the 285 Hz base because its key detection was unclear.)

**Trial result (2026-12-09).** Every check passed:
- tones exact, beat 9 Hz
- right tone in the left ear at -163 dB, so the ears stay separate
- mix = song + bed
- bed at -33.9 LUFS, 18 LU under the song
- song loudness kept (-15.9 LUFS)
- true peak -3.0 dBTP

The full report is in `binaural_dreamforge.report.json`. Rebuild the mix and rename it with the label stem:

```sh
npm run freq:binaural -- --protocol DreamForge realms/tracks/004B_GENESIS/songs/genesis_infinite-mind-create_3m58.flac --out renders/realms
mv renders/realms/TEST_DreamForge_binaural.wav renders/realms/REALMS_004B_GENESIS_DreamForge_L293.7-R302.7Hz_9Hz-alpha_binaural.wav
```

## Still to do

- Suno take ID and style text.
- Song map (`npm run realms:songmap` on the master, not the binaural mix).
- Picture: made "like 002" (reference pics, CIRCUIT code, HyperFrames, in-house tools), render orders, covers (horizontal, vertical Short; NDCH logo), post kit.

## Notes

- **Copy:** no promises and no posting-cadence claims. No health-claim words. Use 💪 instead of heart emojis. No em dashes. Add hashtags wherever the platform allows. Name the bed: "DreamForge binaural · 9 Hz alpha · best with headphones."
