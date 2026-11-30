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
