# Song map

`songmap.py` measures a master once and writes `realms/tracks/<id>/mv/songmap.json`, which every video engine reads
(`lib/songmap.ts` has the types, the validator and the helpers). It answers three questions exactly:

| Question | Field | Measured by |
| --- | --- | --- |
| Where are the beats and bar lines? | `bpm`, `beats`, `downbeats`, `beat_positions` | All-In-One (`allin1`, harmonix-all) |
| Where do verse, chorus, bridge start and end? | `sections` | All-In-One |
| When is each lyric word sung? | `lines[].words[]` | WhisperX transcript to place each line, then wav2vec2 forced alignment of the exact `lyrics.txt` words |

Each line has a `source`: `aligned` (every word force-aligned), `partial` (some word times interpolated) or
`interpolated` (not found in the vocal: an ad lib, a whisper, or Suno sang something else). Interpolated lines are
placed on the first vocal activity in their gap, but they **must be checked by ear** before captions ship.
`stats.words_on_voice` is the share of aligned words that sit on vocal energy; the validator rejects a map under 0.9.

## Run it

```sh
python3 -m venv ~/.venvs/songmap && . ~/.venvs/songmap/bin/activate
pip install -r scripts/songmap/requirements.txt
pip install --no-deps allin1==1.1.0
pip install --no-build-isolation natten==0.21.7 git+https://github.com/CPJKU/madmom
python -I scripts/songmap/songmap.py realms/tracks/001_ABUNDANCE/songs/abundance_aade0467_4m58.flac \
  realms/tracks/001_ABUNDANCE/lyrics.txt realms/tracks/001_ABUNDANCE/mv/songmap.json --work renders/songmap
npx tsx --test songmap.test.ts
```

CPU only, 2 cores: about 6 minutes for structure (Demucs stems plus the 8-model ensemble) and 3 minutes for words on a
5-minute song. `--work` caches stems and analysis; it lives under `renders/` (git-ignored).

## Things to know

- **Use the master, not the binaural mix.** The bed is 18 LU down, but analysis should hear the song as written.
- **`natten_legacy.py`.** allin1's models were trained on NATTEN operations that NATTEN 0.20 and later removed. This file
  re-implements them in plain PyTorch. Its windowing matches current NATTEN's `na1d`/`na2d` to within 2e-6 (checked
  2026-11-30); the relative-position-bias indexing follows the legacy kernel's rule and is validated end to end by the
  Abundance map matching the render orders' hand timings within 2 s.
- **Stems are analysis-only.** Demucs separates the vocal for alignment. The separated audio is never published:
  the Demucs weights carry no explicit licence grant of their own.
- **Model weights.** allin1's weights (Hugging Face `taejunkim/allinone`) state no licence; the code is MIT. Used for
  measurement only, nothing from them ships in a video.
- **WhisperX** is BSD-2-Clause. Its sentence splitter (NLTK Punkt) is replaced by "one sentence per line", which is
  exact here because each lyric line is aligned on its own.
