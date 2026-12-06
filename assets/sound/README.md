# NDCH sound assets

| File | What | Source and licence |
| --- | --- | --- |
| `tuning_fork_A440_cc0.ogg` | A real tuning fork, struck once and left to ring: 27.3 s, mono, 48 kHz, fundamental 440.3 Hz, one clean strike at 0.00 s and a long natural decay (about 1.3 dB a second). | [Tuning-fork-440Hz.ogg](https://commons.wikimedia.org/wiki/File:Tuning-fork-440Hz.ogg) by jmuehlhans, Wikimedia Commons, **CC0** (public domain: commercial use, no credit required). |

## Tuning fork: how to use it

- **Re-tune by playback speed**, not pitch-shifting: resample by `f / 440.33`. A higher note then rings shorter and a lower one longer, as real forks do. `art/resonance/audio_v2.py` (`fork()`) does this and was checked with an FFT: D5, A4, F5, G4 and D4 all land within 2 Hz.
- Keep every note in the bed's key. RESONANCE used D minor pentatonic over a D drone.
- **Candidate official ending sound (not a rule yet):** the owner is considering this strike as the sound every NDCH video ends on. RESONANCE's end card already uses it: a low D (293.7 Hz) as the emblem is struck, with its rings carrying into the loop. Make it a rule in `DIRECTION.md` once the owner confirms.
