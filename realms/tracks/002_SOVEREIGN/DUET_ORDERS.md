# REALMS 002 · SOVEREIGN: render orders for Duet

> **Release slot 002.** Produced ahead of its turn. Do not post until 001 is released. Every title card, file and caption says 002. See `realms/README.md` → Release order.

**Label:** REALMS 002 · SOVEREIGN · Binaural: Core Reboot · L 246.942 Hz / R 254.772 Hz · 7.83 Hz beat (theta)

Every lesson from the Genesis v1 review (`../004_GENESIS/DUET_ORDERS.md`) applies here from the first render:

1. **Captions.** Soft dark shadow or outline on every word. Dimmed upcoming words at 60% opacity or more. Readable on a phone at arm's length in every frame.
2. **Loudness.** Bring the final mix (song + bed together) to -14 ±1 LUFS, with a true peak of -1 dBTP or lower. The master is at -15.1 LUFS, so apply about +1.1 dB, then re-run the binaural checks.
3. **Colour.** Encode `yuv420p` in TV range, not `yuvj420p`.
4. **Watermark.** Use the flat mark from `assets/brand/flat/` at 64–96 px and about 80% opacity. This is a dark, night-sea song, so gold should hold throughout. Switch to cream only if a scene turns bright.
5. **Title card.** "NDCH REALMS · 002 / I AM SOVEREIGN / SOVEREIGN", with the full gold emblem. Underneath: `Core Reboot · 7.83 Hz theta · 🎧 best with headphones`.

## Visual direction (suggested)

The lyrics paint one image: a lighthouse on stone at night, with the sea moving and the tower still.

- **Intro:** tide and sea wind, the lamp off.
- **First chorus:** the lamp comes on.
- **Bridge:** the cello alone with the voice, so pull in close on the lamp room.
- **Final chorus:** the low choir enters, and the beam sweeps wide.
- **Outro:** "Sovereign." on a single bell, then fade to the steady lamp.

Keep the motion slow throughout, at 68 BPM. Nothing frantic.

## Cuts

The full song runs 5:23. Timings are from a transcription of the master.

- **Reels, TikTok, Facebook (`_cut3m`):** run from **2:45.8 to 5:23 (2:37)**. It opens on the sung hook, "I am sovereign in my own house" (chorus 2), with the series tag small in the corner, then the bridge ("I have kept my word when no one watched…"), the build, the final chorus with the choir, and the outro to the closing bell. No audio fade is needed; the song ends on its own hush, and the picture dissolves back into frame one. (Revised Dec 1, 2026: the first cut opened at 2:31 on "Breathe in, slow", which the hook-first rule in `GROWTH_PLAYBOOK.md` rules out.)
- **Hook clip (`_hook`, 19.3 s):** run from **4:22.7 to 4:42.0**: "I am sovereign, I am steady" through "Hold the lamp and let it burn" in the final chorus with the choir, ending on a 1.5 s fade back into its first frame. It posts as its own reel that points to the full video.
- **Short (`_short`, 56 s):** run from **3:56 to 4:52**: the build ("Where I place my mind, I lead"), the final chorus with the choir, then "Breathe in. Feel the floor." It fades out over 1.5 s just before "I choose."
- **YouTube:** use the full 5:23, from 0:00 (the sea wind and bell before the first line included). The full versions keep the title card.

The captions in each cut must match the audio exactly.

## Naming

```
REALMS_002_SOVEREIGN_CoreReboot_L246.9-R254.8Hz_7.83Hz-theta_binaural_youtube.mp4
REALMS_002_SOVEREIGN_CoreReboot_L246.9-R254.8Hz_7.83Hz-theta_binaural_vertical.mp4
REALMS_002_SOVEREIGN_CoreReboot_L246.9-R254.8Hz_7.83Hz-theta_binaural_cut3m.mp4
REALMS_002_SOVEREIGN_CoreReboot_L246.9-R254.8Hz_7.83Hz-theta_binaural_hook.mp4
REALMS_002_SOVEREIGN_CoreReboot_L246.9-R254.8Hz_7.83Hz-theta_binaural_short.mp4
```

## Before it ships

- **Post kit:** `posts/realms/002_SOVEREIGN.json` with `"binaural": { "protocol": "Core Reboot" }`.
- **QC:** run `freq:qc`, or its REALMS equivalent, and post only on READY.
- **By hand:**
  - one full watch on a phone with headphones
  - the one-earbud test (the beat should disappear)
- **Review:** send v1 back for review before posting.
