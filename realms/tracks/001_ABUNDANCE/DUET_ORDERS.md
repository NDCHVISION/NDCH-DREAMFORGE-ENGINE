# REALMS 001 · ABUNDANCE: render orders for Duet

> **Release slot 001.** This is the series opener and the first REALMS video to post.

**Label:** REALMS 001 · ABUNDANCE · Binaural: DreamForge · L 293.665 Hz / R 302.665 Hz · 9 Hz beat (alpha)

Every lesson from the Genesis v1 review (`../004_GENESIS/DUET_ORDERS.md`) applies from the first render:

1. **Captions.** Soft dark shadow or outline on every word. Dimmed upcoming words at 60% opacity or more. Readable on a phone in every frame, especially over the bright glass and sunlight.
2. **Loudness.** Bring the final mix (song + bed together) to -14 ±1 LUFS, with a true peak of -1 dBTP or lower. The master is at -15.7 LUFS, so apply about +1.7 dB (there is about 2.8 dB of headroom), then re-run the binaural checks.
3. **Colour.** Encode `yuv420p` in TV range.
4. **Watermark.** Use the flat mark from `assets/brand/flat/` at 64–96 px and about 80% opacity. This is a bright, sunlit song, so start with **cream** and use gold only on darker shots.
5. **Title card.** "NDCH REALMS · 001 / THIS IS ABUNDANCE / ABUNDANCE", with the full gold emblem. Underneath: `DreamForge · 9 Hz alpha · 🎧 best with headphones`. As the series opener, it may hold about 1 s longer than the others.

## Visual direction (suggested)

The lyrics set the whole video in a glass conservatory or greenhouse at dawn.

- **Intro:** rain on the glass, then light breaking through ("Light on the glass…").
- **Verse 1:** close shots of seed envelopes labelled by hand and an open ledger on a workbench.
- **Choruses:** the room opens up wide, and the plants have grown a little more each time.
- **Bridge:** one voice and the harp; a quiet afternoon chair by the window.
- **Final chorus:** the key lifts a whole step. Full morning light, everything in bloom, and the door opens outward.
- **Outro:** seeds in open hands, then light on the glass.

Show warm growth and craft. Never show money, cash or luxury goods.

## Cuts

The full song runs 4:58. Timings are from a transcription of the master.

- **Reels, TikTok, Facebook (`_cut3m`):** run from **1:54 to 4:52 (2:58)**. That is verse 2 ("Someone's asking for what I know how to make…"), chorus 2, the guitar and harp break, the bridge ("What would I do with a free afternoon?"), "Open the door", the key-change final chorus, and the outro to "Abundance". End with a 2 s fade.
- **Short (`_short`, 59 s):** run from **3:31 to 4:30**: "Save a little for the winter…", then "Open the door" (3:36), the key-change final chorus (3:42), and "Seeds in my hands, light on the glass, today I plant and today I plan". End with a 1.5 s fade.
- **YouTube:** use the full 4:58.

The captions in each cut must match the audio exactly.

## Naming

```
REALMS_001_ABUNDANCE_DreamForge_L293.7-R302.7Hz_9Hz-alpha_binaural_youtube.mp4
REALMS_001_ABUNDANCE_DreamForge_L293.7-R302.7Hz_9Hz-alpha_binaural_vertical.mp4
REALMS_001_ABUNDANCE_DreamForge_L293.7-R302.7Hz_9Hz-alpha_binaural_cut3m.mp4
REALMS_001_ABUNDANCE_DreamForge_L293.7-R302.7Hz_9Hz-alpha_binaural_short.mp4
```

## Before it ships

- **Post kit:** `posts/realms/001_ABUNDANCE.json` with `"binaural": { "protocol": "DreamForge" }`. As the series opener, the copy may introduce REALMS in one line (for example "REALMS · 001. A song for each realm of a life."). No promises of what is coming or when.
- **QC:** run `freq:qc`, or its REALMS equivalent, and post only on READY.
- **By hand:**
  - one full watch on a phone with headphones
  - the one-earbud test (the beat should disappear)
- **Review:** send v1 back for review before posting.

## Timing (added 2026-11-30)

Build every cut, scene change and caption from `mv/songmap.json` (see `lib/songmap.ts`), not from the times above or the style prompt.

- **Tempo:** measured 89.6 BPM (median beat interval), not the 92 BPM in `style.txt`.
- **Sections (measured):** intro 0:00, verse 1 0:31, chorus 1:14, verse 2 1:55, chorus 2:28, bridge section 3:00 (sung bridge from 3:11), "Open the door" 3:37, key-change final chorus 3:42, outro 4:27.
- **Captions:** 53 of 54 lines are force-aligned word by word. The one exception is the whispered intro line "Light on the glass...", placed at 0:08.6 on the first vocal activity; check it by ear before captions ship.

## Release files (2026-12-01)

**Release files:** [`realms-001`](https://github.com/NDCHVISION/NDCH-DREAMFORGE-ENGINE/releases/tag/realms-001) (draft created 2026-12-02; the owner attaches these files and publishes).

These go on the GitHub release **`realms-001`**, never into git. The release is **not created yet**: creating releases
was refused for the session that made this list, so the owner (or a session allowed to) creates it and uploads these
exact files. QC for each video: `qc/<file>.report.json` (all five READY). How they were made: `mv/RENDER.md`.

| File | Where in the project folder | Bytes | SHA-256 |
| --- | --- | ---: | --- |
| `REALMS_001_ABUNDANCE_DreamForge_L293.7-R302.7Hz_9Hz-alpha_binaural_youtube.mp4` | `realms/_inputs/001_ABUNDANCE/release/` (tar parts) | 632978080 | `7b2b48763f14824266a193c86b02b49ba3820a5a37fdc925df9f14fd0972d05c` |
| `REALMS_001_ABUNDANCE_DreamForge_L293.7-R302.7Hz_9Hz-alpha_binaural_vertical.mp4` | `realms/_inputs/001_ABUNDANCE/release/` (tar parts) | 616694778 | `8454ea9ef35a5b0692d446b1221587d88b861d9b97cf3ece4069f041b27ab5ba` |
| `REALMS_001_ABUNDANCE_DreamForge_L293.7-R302.7Hz_9Hz-alpha_binaural_cut3m.mp4` | `realms/001_abundance_v2/` | 309181922 | `a5dcd755680a0392f4151cd5c2bb8ccc0a430d011a2b90d61339a30540837d9b` |
| `REALMS_001_ABUNDANCE_DreamForge_L293.7-R302.7Hz_9Hz-alpha_binaural_hook.mp4` | `realms/001_abundance_v2/` | 29392698 | `775f2667dd81e0ff2cbcdf99ea1943d44934acde38791c433d6961e2486e9abe` |
| `REALMS_001_ABUNDANCE_DreamForge_L293.7-R302.7Hz_9Hz-alpha_binaural_short.mp4` | `realms/001_abundance_v2/` | 111918778 | `8b00c2da3ca2764744ce6bbae90682dc7a4d34c71e17211621a609453f5660d8` |
| `REALMS_001_ABUNDANCE_DreamForge_L293.7-R302.7Hz_9Hz-alpha_binaural.wav` (the mix) | `realms/_inputs/001_ABUNDANCE/audio/` | 85825354 | `b7db8ed03ca34af1e89f9315540c56b1c86c344dc0ee531447960e4078988aaa` |

The full-quality `_youtube` and `_vertical` are each stored as an uncompressed tar split into parts, because the project
folder drops single files over about 500 MB and rewrites MP4 headers. Rebuild each with
`cat <name>.mp4.tar.part* | tar xf -`, check it with `sha256sum`, and upload the extracted file. Do not upload the
`_youtube` and `_vertical` in `realms/001_abundance_v2/`: those are the 9 Mbps review copies.
The project folder writes a content-credentials (C2PA) block into media files it stores; upload the files listed here as
they are, since a copy written back into the folder gets a new block and a new hash.

## Pre-render QC is now a hard gate (added 2026-12-07 from the 002B production pass)

`CIRCUIT_QUALITY.md` (repo root) applies to this rebuild. Before 001's plates render, `realms_001.html` must expose
`window.QC` (see `realms_002B.html` for the pattern) and pass `node qc_circuit.mjs realms_001.html` in `freq/circuit/`,
with the report committed. `render_realms.mjs` refuses 1080p plates until then. When it passes, remove 001 from
`PENDING` in `circuit-quality.test.ts`.
