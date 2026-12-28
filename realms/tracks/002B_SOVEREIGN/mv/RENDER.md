# REALMS 002B · SOVEREIGN: render inputs

> **2026-12-24:** the Dec 7 render's files were never attached: there is no `realms-002B` release and they are not in the REALMS channel's files, so the picture still has to be made. The owner moved REALMS to Blender (photoreal and other looks): see `../blender_look/LOOKTEST.md`.

**Rendered 2026-12-07 (production pass, PR #407).** Plates: 1920×1080 and 1080×1920, 24 fps, 10,194 frames each, from
`realms_002B.html` after `qc_circuit.mjs` passed (`freq/circuit/qc/realms_002B.qc.json`). RealmsMV masters at CRF 12,
muxed with the mix below (SHA-256 `c16677e8…`). `npm run realms:qc`: every video and audio check passes; NOT READY only
for the missing covers, plus three review items (76 sheet words never sung, one line crossing the end of `_cut3m` and of
`_hook`). Reports: `../qc/`. The five MP4s go on the draft release `realms-002B`, never in git (the rendering session could not create releases; the owner attaches them).

This folder holds everything the full render reads, built and measured on 2026-12-06.

## Inputs (this folder)

| File | What it is | Made by |
| --- | --- | --- |
| `songmap.json` | Measured tempo (77 BPM), 546 beats, downbeats, sections and every lyric word's sung time. 104 of 130 lines force-aligned, 26 interpolated (21 of those are the post-chorus and outro the take never reached); `words_on_voice` 1.0. | `scripts/songmap/songmap.py` on the master |
| `timing.json` | The captions, word by word, in the shape `realms_align.py` writes. Captions end on "I am free to choose my way" (7:01.09). | `remotion/scripts/realms_timing_from_songmap.py realms/tracks/002B_SOVEREIGN --caption-until 421.05` |
| `sections.json` | Measured section starts, ends and line starts, for reference and as `realms_align.py` overrides if anyone re-aligns. | from `timing.json` |
| `realm.json` | `number` "002B", `title` "I BELONG TO MYSELF", hook words, 002's palette, gold mark, 24 fps, world `video` (the CIRCUIT scene renders the plates; RealmsMV adds captions, mark and title card), Short, reel and hook windows. | by hand from the measurements below |
| `run/master_audio.sh` | Builds the release audio in one step. | |

```
. ~/.venvs/songmap/bin/activate   # setup: scripts/songmap/README.md
python -I scripts/songmap/songmap.py realms/tracks/002B_SOVEREIGN/songs/sovereign_159e6d2d_7m05.flac \
  realms/tracks/002B_SOVEREIGN/lyrics.txt realms/tracks/002B_SOVEREIGN/mv/songmap.json --work renders/songmap
python3 -I remotion/scripts/realms_timing_from_songmap.py realms/tracks/002B_SOVEREIGN --caption-until 421.05
npm run realms:prep -- 002B          # works with "002B" as is; falls back to --no-plates until the plates exist
```

## Audio

`bash realms/tracks/002B_SOVEREIGN/mv/run/master_audio.sh` writes
`renders/realms/REALMS_002B_SOVEREIGN_CoreReboot_L246.9-R254.8Hz_7.83Hz-theta_binaural.wav` (git-ignored; it goes on the
release `realms-002B`):

- Core Reboot bed, all ten `freq:binaural` checks passed (tones exact, right tone in the left ear at -161.3 dB, mix =
  song + bed, bed -33.7 LUFS).
- +1.7 dB, then the fade 7:01.1 → 7:03.4, then silence to the song's own end (7:04.76).
- Measured: **-14.0 LUFS integrated, true peak -1.1 dBTP, LRA 5.6 LU.** Re-checked on the finished file: left ear
  246.94 Hz, right ear 254.77 Hz, the other ear's tone about 29 dB down (that is the song itself in that bin; the
  null test above is the separation check), last 1.2 s digital silence.
- SHA-256 when this session wrote it: `c16677e851e4fc648f507d64ec90405d33ba21e61f324f6847b06b92c6c4ccac`.

Because the gain and the fade are already in this WAV, `realm.json` sets `release.gainDb` to 0 and the cut3m fade to 0.
Mux the plain WAV under every version; per-window gains below are on top of it.

| Window | Seconds | Loudness before its own gain | Window gain | Notes |
| --- | --- | --- | --- | --- |
| full (`_youtube`, `_vertical`) | 0–424.76 | -14.0 LUFS | 0 | holds the steady lamp for the last 1.4 s of silence |
| `_cut3m` | 260.31–423.4 (2:43.1) | -12.9 LUFS | -0.9 dB | opens on chorus 2's "I belong to myself" |
| `_hook` | 396.6–414.6 (18.0 s) | -12.9 LUFS | -1.1 dB | final chorus, "I belong to myself" → "My choices are mine to make"; 1.2 s fade |
| `_short` | 365.23–423.03 (57.8 s, bar-locked by realms-prep) | -13.0 LUFS | 0 | opens "I protect what matters"; 0.5 s tail fade |

## Check the five interpolated caption lines by ear

The song map could not find these in the vocal, so their times are spread between their neighbours:

| Line | Placed at | Section |
| --- | --- | --- |
| Sovereign | 4:42.4 | Chorus 2 |
| Sovereign | 4:53.1 | Chorus 2 |
| Through the silence, through the sound | 6:41.3 | Final Chorus |
| I am steady | 6:54.3 | Final Chorus |
| I am present | 6:55.8 | Final Chorus |
