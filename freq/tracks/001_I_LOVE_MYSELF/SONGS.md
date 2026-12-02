# FREQ 001 · I LOVE MYSELF: source audio and binaural render

The original song WAV isn't in the repo yet. What's here came from the released under-3:00 video `NDCH_FREQ_001_I_LOVE_MYSELF_SHORT_1.mp4`, uploaded 2026-12-02 (1080×1920, 30 fps, 2:58.9, sha256 `54e36f2b…`).

| File | What it is |
| --- | --- |
| `songs/i_love_myself_cut3m_audio_from_released_short_2m59.flac` | That video's audio, losslessly stored. It was AAC in the video, so it is **not** the master: use the original WAV for any new full-length render when it's added. |
| `FREQ_001_I_LOVE_MYSELF_binaural.report.json` | The binaural build on that audio. |
| `qc/FREQ_001_I_LOVE_MYSELF_cut3m_binaural.qc.md` | `freq:qc` on the rebuilt video. |

## Binaural

The uploaded video had no usable bed: no clean 285/294 Hz tones and no separation between the ears. The build was rerun with the post kit's protocol, **DreamForge** with `key_lock: false` (left 285 Hz / right 294 Hz, 9 Hz beat, 18 LU under the song). Every check passed: tones exact, ears separate, mix = song + bed, song loudness kept (−14.2 LUFS), headroom fine.

The new audio was laid back on the original picture with the video stream copied, not re-encoded, as `FREQ_001_I_LOVE_MYSELF_cut3m_binaural.mp4` (sha256 `4cf595d0…`, 105 MB). It's too big for git and belongs on a GitHub release `freq-001`, which hasn't been created yet (this session can't create releases); until then the file is with Dr. Nkrumah.

## QC on the rebuilt video

Passing: codec, frame rate, length, AAC 48 kHz, −14.2 LUFS, −2.5 dBTP, true stereo, tones L 284.999 / R 293.999 Hz with a 9.000 Hz beat, right tone 30 dB stronger in the right ear, captions match the lyric sheet, safe zones.

Expected failures:
- **full / short missing:** only the under-3:00 cut was uploaded.
- **opens on the hook:** `captions_short.ass` doesn't start its first sung line at 0:00. That rule came after 001 was released; this cut is already public, so it isn't reworked.
