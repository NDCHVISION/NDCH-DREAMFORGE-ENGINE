# Spec ad audio (Buck Mason, Proper Cloth)

`build_mix.py` cuts each Suno bed to its ad length with one beat-aligned splice into the track's own ending, then adds synthesized sound effects. Output is loudness-normalized (two-pass ffmpeg loudnorm) to -14 LUFS, true peak -1.5 dBTP.

| Ad | Track (Suno, Premier) | Splice | Length | SFX |
|---|---|---|---|---|
| Buck Mason Toughknit | SPEC_BM_Toughknit.wav, 83.4 BPM | 9.52 s -> 21.04 s (16 beats, phase kept) | 17.5 s | thread snap 6.30 s (stitch unravels), stamp thud 14.62 s |
| Proper Cloth Custom Fit | SPEC_PC_Custom_Fit.wav, ~140 BPM | 10.03 s -> 26.96 s (40 beats), hidden under the cut to the end card | 13.65 s | tape zip 0.45 s (readout), chalk scrape 6.22 s (wipe) |

Picture cuts were moved onto the beat grid: BM 3.04 / 6.64 / 11.68 / 13.84, PC 3.23 / 6.22 / 10.03. The WAVs are not committed.
