# REALMS 004 · GENESIS: orders for Duet, render v2

> **Release slot 004.** Produced ahead of its turn. Do not post until 001, 002 and 003 are released. Every title card, file and caption says 004. See `realms/README.md` → Release order.

**Label:** REALMS 004 · GENESIS · Binaural: DreamForge · L 285 Hz / R 294 Hz · 9 Hz beat (alpha)

This review covers the first render, `REALMS_004_GENESIS_DreamForge_L285-R294Hz_9Hz-alpha_binaural_vertical_2.mp4`, reviewed on 2026-11-29.

## Keep (this works)

- **The concept:** a sun that rises over the length of the song, and stepping stones on the path that light up one by one. They show "one honest step, then the next" without words.
- **The title card:** "NDCH REALMS · 004 / BEGIN AGAIN / GENESIS", with the full gold emblem.
- **The audio:** the binaural tones survived the AAC encode. Measured in the video: left 285 Hz and right 294 Hz, each about 33 dB above the music around it, with the ears separate.
- **The caption style:** word by word, with the sung word bright and the upcoming words dimmed.

## Fix, in this order

1. **Caption contrast. This is the main fix.** The hook ("Begin again, begin again", from about 2:27) is gold text on the brightest gold sky. The dimmed upcoming words vanish there too, as at 2:44 ("shape to the day").
   - Give every caption a soft dark shadow or outline. A blurred shadow at about 40% black, 6–8 px, is enough.
   - During the bright choruses, either move the captions down onto the darker mountain band, or raise the dimmed words to at least 60% opacity.
   - The test: every word must be readable on a phone at arm's length, in every frame.

2. **Loudness.** The video measures -15.3 LUFS. The release gate wants -14 ±1 LUFS with a true peak of -1 dBTP or lower.
   - Raise the final mix by about +1.3 dB. There is room: the true peak is -3.2 dBTP.
   - Apply the gain to the finished mix (song + bed together), so the bed stays 18 LU under the song.
   - Re-run the binaural checks afterwards.

3. **Colour range.** The video is encoded as `yuvj420p` (full range). Re-encode as `yuv420p` (TV range), with `-pix_fmt yuv420p -color_range tv` and `-vf scale=out_range=tv`, so phones don't wash out or crush the gold.

4. **Watermark.** The beveled emblem in the corner turns to mush at that size and disappears against the gold sky late in the song.
   - Use the flat mark from `assets/brand/flat/` (PR #246) at 64–96 px and about 80% opacity.
   - Use `ndch_mark_flat_gold` while the sky is dark. Cross-fade to `ndch_mark_flat_cream` before the sky turns gold, at about 1:50.
   - Keep the full gold emblem on the title card only.

5. **Binaural label on screen.** Under "GENESIS" on the title card, add a small line: `DreamForge · 9 Hz alpha · 🎧 best with headphones`. Use the same type as "NDCH REALMS · 004", a little smaller.

6. **Cuts.** The full song runs 3:27.
   - **Reels, TikTok, Facebook (`_cut3m`):** run from **0:54.9 to 3:07.6** (changed in review: reels open on the hook). Frame one is the first chorus, "Begin again, begin again", with the series tag small in a corner; it keeps the second verse, the bridge and the final chorus, and fades back into frame one over 2 s. Verse 1 and the intro are left to the YouTube version.
   - **Hook reel (`_hook`):** **2:27.3 to 2:48.6** (21.3 s), the final chorus, captions on, 1.5 s fade, posted as its own reel pointing to the full video.
   - **Short (`_short`, 59 s):** run from **2:08 to 3:07**: the nearly a cappella bridge ("Where I was is not a verdict…"), then the final chorus, where the missing beat lands, then the outro "Begin again".
   - The captions in each cut must match the audio exactly.

## Naming

Follow the stem in `realms/README.md`:

```
REALMS_004_GENESIS_DreamForge_L285-R294Hz_9Hz-alpha_binaural_youtube.mp4
REALMS_004_GENESIS_DreamForge_L285-R294Hz_9Hz-alpha_binaural_vertical.mp4
REALMS_004_GENESIS_DreamForge_L285-R294Hz_9Hz-alpha_binaural_cut3m.mp4
REALMS_004_GENESIS_DreamForge_L285-R294Hz_9Hz-alpha_binaural_hook.mp4
REALMS_004_GENESIS_DreamForge_L285-R294Hz_9Hz-alpha_binaural_short.mp4
```

Use `.mp4` only. The upload came through as `.bin`.

## Before it ships

- **Post kit.** REALMS has no post kit yet. Make `posts/realms/004_GENESIS.json`, modelled on the FREQ kits, with `"binaural": { "protocol": "DreamForge" }`, or extend `freq:qc` to read REALMS posts. The copy must:
  - name the protocol and the beat ("DreamForge binaural · 9 Hz alpha · best with headphones")
  - use hashtags on every platform that allows them
  - use 💪, never heart emojis
  - make no promises and no posting-cadence claims
  - use no health-claim words
- **QC gate.** Run `freq:qc`, or its REALMS equivalent, on the exact upload files. Post only on READY.
- **By hand:**
  - one full watch on a phone with headphones
  - the one-earbud test (the beat should disappear)
  - the hook captions readable on the bright sky
  - the watermark visible in the last minute

Send the v2 vertical file back for review before posting.

## Release files (2026-12-01)

These go on the GitHub release **`realms-004`**, never into git. The release is **not created yet**: creating releases
was refused for the session that made this list, so the owner (or a session allowed to) creates it and uploads these
exact files from the project folder (`realms/004_genesis_v2/`, `realms/004_genesis_v3/`, `realms/_inputs/004_GENESIS/audio/`).
Check them with `sha256sum -c` before and after upload. QC for each: `qc/<file>.report.json` (all five READY).
How they were made: `mv/RENDER.md`.

| File | From | Bytes | SHA-256 |
| --- | --- | ---: | --- |
| `REALMS_004_GENESIS_DreamForge_L285-R294Hz_9Hz-alpha_binaural_youtube.mp4` | v2 | 77517224 | `f8a3702c6169a8dd75c1ca12c387e12943616917d6c99b9853f0f0c22b371e27` |
| `REALMS_004_GENESIS_DreamForge_L285-R294Hz_9Hz-alpha_binaural_vertical.mp4` | v2 | 81740278 | `837b94bc7f70a78f8fca989be7795a8ea10259057da366dbb4f6cd79971204ce` |
| `REALMS_004_GENESIS_DreamForge_L285-R294Hz_9Hz-alpha_binaural_cut3m.mp4` | v3 | 57472653 | `4b0f2094d1b57dff097efbee1564aaa8a54612af1633213ecb08ad111ee54109` |
| `REALMS_004_GENESIS_DreamForge_L285-R294Hz_9Hz-alpha_binaural_hook.mp4` | v3 | 9971020 | `70b2df3ffeef82e8fe968f61ab4cd67e10f457b96a0b7640f3a5b6792ffb5931` |
| `REALMS_004_GENESIS_DreamForge_L285-R294Hz_9Hz-alpha_binaural_short.mp4` | v2 | 24841742 | `858d4fe8c3b5e68a488416c14d4850f5f5123ae4aaa1b45c8b96c38ba30d0f4a` |
| `REALMS_004_GENESIS_DreamForge_L285-R294Hz_9Hz-alpha_binaural.wav` (the mix) | v2 | 59476810 | `0cbb81652bd17a1ab8dfea682810008fc23f4a5fe60f1a1e73cbfb75732abbb6` |

The v2 `_cut3m` (`d60bac2a…`) is superseded by the v3 one above (it opened on the intro, not the hook).

These are the hashes of the files as stored in the project folder. That storage writes a content-credentials (C2PA)
block into every media file it holds, so each hash differs from the one realms-mux first wrote. Upload the stored files
as they are; a copy written back into the project folder gets a new block and a new hash.
