# REALMS 002 · SOVEREIGN: render orders for Duet

> **Release slot 002.** Do not post until 001 is released. Every title card, file and caption says 002. See `realms/README.md` → Release order.

> **The take changed on 2026-11-29.** The owner's final choice is ChatGPT take `159e6d2d` (7:05). Discard anything rendered from the earlier take `e645755b` (5:23).

**Label:** REALMS 002 · SOVEREIGN · Binaural: Core Reboot · L 246.942 Hz / R 254.772 Hz · 7.83 Hz beat (theta)

Every lesson from the Genesis v1 review (`../004_GENESIS/DUET_ORDERS.md`) applies from the first render:

1. **Captions.** Soft dark shadow or outline on every word. Dimmed upcoming words at 60% opacity or more. Readable on a phone in every frame.
2. **Loudness.** Bring the final mix (song + bed together) to -14 ±1 LUFS, with a true peak of -1 dBTP or lower. The master is at -15.7 LUFS, so apply about +1.7 dB, then re-run the binaural checks.
3. **Colour.** Encode `yuv420p` in TV range.
4. **Watermark.** Use the flat mark from `assets/brand/flat/` at 64–96 px and about 80% opacity. This is a night-sea song, so gold should hold throughout. Switch to cream only if a scene turns bright.
5. **Title card.** "NDCH REALMS · 002 / I BELONG TO MYSELF / SOVEREIGN", with the full gold emblem. Underneath: `Core Reboot · 7.83 Hz theta · 🎧 best with headphones`.

## Rebuild list: work made for the old take

Main already holds Sovereign video work built on the old take (`e645755b`, 5:23, hook "I am sovereign, I am steady"). None of it fits the new take. Rebuild each item before rendering:

| File | What is stale |
| --- | --- |
| `mv/timing.json` | Points at `sovereign_e645755b_5m23.flac` (removed) and holds the old song's line timings. Re-align to `sovereign_159e6d2d_7m05.flac` and the new `lyrics.txt`. |
| `mv/sections.json` | Old song structure. The new song adds an intro verse, a breakdown and a post-chorus, and has long instrumental passages. |
| `mv/realm.json` | `title` "I AM SOVEREIGN" → "I BELONG TO MYSELF"; `bpm` 68 → 78; `hook` words → "belong", "myself" (and "sovereign"). The lighthouse world and palette still fit. |
| `posts/realms/002_SOVEREIGN.json` | Quotes the old hook, says "full 5:23", and lists the old cuts (3:56–4:52, 2:31–5:23). Use the new hook, 7:05, and the cuts below. |
| Covers and any renders | Remake if they carry the old title line. |

## The ending: fade every version

The take is cut off mid-phrase at 7:05 ("Sovereign… the ocean—"). To hide that:

- **Start a fade at 6:59,** after "I am free to choose my way", and reach silence by **7:03.5**. The last clear word is "Sovereign".
- **Let the picture outlast the audio.** Hold the final image (the steady lamp) for about 2 s of silence after the fade.
- **Stop the captions at "I am free to choose my way" / "Sovereign".** Nothing after that is sung.

## Visual direction (suggested)

The style text describes a monumental lighthouse above a night ocean, "intimate yet immense".

- **Intro (0:00–0:24):** instrumental. Ocean, the four-note piano motif, the tower in silhouette.
- **Verses:** the water moves and the tower does not.
- **Choruses:** the lamp turns and the beam sweeps.
- **Instrumental passages (about 2:36–3:04 and 4:50–5:12):** slow wide shots. Leave them without captions.
- **Bridge and breakdown (5:12–6:35):** move in close on the lamp room. One affirmation line at a time, in step with the rhythm.
- **Final chorus (6:36):** widest shot, full beam.

Keep the motion slow throughout.

## Cuts

The full song runs 7:05. Timings are from a transcription of the master.

- **YouTube:** the full song, faded as above, ending at about 7:05 with the picture held.
- **Reels, TikTok, Facebook (`_cut3m`):** run from **4:08 to 7:03.5 (2:55)**. It opens on the second "Let the waters rise and fall", then chorus 2, the bridge, the breakdown ("I direct my attention…"), and the final chorus, with the fade above.
- **Short (`_short`, 59 s):** run from **6:05 to 7:03.5**: "I protect what matters… I trust myself to choose, even when I do not know", then the final chorus, with the fade above.

The captions in each cut must match the audio exactly.

## Naming

```
REALMS_002_SOVEREIGN_CoreReboot_L246.9-R254.8Hz_7.83Hz-theta_binaural_youtube.mp4
REALMS_002_SOVEREIGN_CoreReboot_L246.9-R254.8Hz_7.83Hz-theta_binaural_vertical.mp4
REALMS_002_SOVEREIGN_CoreReboot_L246.9-R254.8Hz_7.83Hz-theta_binaural_cut3m.mp4
REALMS_002_SOVEREIGN_CoreReboot_L246.9-R254.8Hz_7.83Hz-theta_binaural_short.mp4
```

## Before it ships

- **Post kit:** `posts/realms/002_SOVEREIGN.json` with `"binaural": { "protocol": "Core Reboot" }`.
- **QC:** run `freq:qc`, or its REALMS equivalent, and post only on READY.
- **By hand:**
  - one full watch on a phone with headphones
  - the one-earbud test (the beat should disappear)
  - listen to the last 10 s of every version: no cut-off word
- **Review:** send v1 back for review before posting.
