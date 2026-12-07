# REALMS 002B · SOVEREIGN: render orders for Duet

> **Release slot 002B: the second Sovereign song.** It posts after 002 and before 003. Every title card, file and caption says 002B. See `realms/README.md` → Release order.

> **This is a new, separate video.** 002 (PERP take `e645755b`, "I Am Sovereign") stays exactly as it is, with all the work already done on it. Build 002B beside it; do not replace anything.

**Label:** REALMS 002B · SOVEREIGN · Binaural: Core Reboot · L 246.942 Hz / R 254.772 Hz · 7.83 Hz beat (theta)

Every lesson from the Genesis v1 review (`../004_GENESIS/DUET_ORDERS.md`) applies from the first render:

1. **Captions.** Soft dark shadow or outline on every word. Dimmed upcoming words at 60% opacity or more. Readable on a phone in every frame.
2. **Loudness.** Bring the final mix (song + bed together) to -14 ±1 LUFS, with a true peak of -1 dBTP or lower. The master is at -15.7 LUFS, so apply about +1.7 dB, then re-run the binaural checks.
3. **Colour.** Encode `yuv420p` in TV range.
4. **Watermark.** Use the flat mark from `assets/brand/flat/` at 64–96 px and about 80% opacity. This is a night-sea song, so gold should hold throughout. Switch to cream only if a scene turns bright.
5. **Title card.** "NDCH REALMS · 002B / I BELONG TO MYSELF / SOVEREIGN", with the full gold emblem. Underneath: `Core Reboot · 7.83 Hz theta · 🎧 best with headphones`.

## Hero: the Soldier (locked)

**002B's hero is the Soldier, as approved in review round 3. Do not swap him for David or any other character.**

- **Model:** `freq/circuit/Soldier.glb`, which `freq/circuit/setup.sh` downloads from the three.js r170 examples. It is a Mixamo character, so the same rules as David apply: fine to use in the video, never commit the raw file (`.gitignore` already blocks `*.glb`).
- **Look:** keep it exactly as in round 3, an ink-black silhouette with the gold rim light from the lamp. No face is shown.
- **Rendering:** `realms_002B.html` uses the Soldier by default. Do not pass `?hero=` on any 002B render, whether it's a test or a final.
- **Changing it** takes Dr. Nkrumah's say-so. A different hero means a new test render and review before any full render.

## What 002B needs that 002 has

Make these new for 002B. The 002 files are the model:

- `mv/timing.json`, `mv/sections.json` and `mv/realm.json`, aligned to `songs/sovereign_159e6d2d_7m05.flac` and this folder's `lyrics.txt`. In `realm.json`: `number` "002B", `title` "I BELONG TO MYSELF", `bpm` 78, hook words "belong", "myself" and "sovereign".
- `posts/realms/002B_SOVEREIGN.json`, with this song's hook, the REALMS listening note, and the cuts below.
- Covers.

**Tooling:** post numbers and folder names have been digits only until now. Check that `lib/post-kit.ts` (`posting`, `findPost`), the QC script and the renderer accept "002B", and extend them if they do not.

## The ending: fade every version

The take is cut off mid-phrase at 7:05 ("Sovereign… the ocean—"). To hide that:

- **Start a fade at 6:59,** after "I am free to choose my way", and reach silence by **7:03.5**. The last clear word is "Sovereign".
- **Let the picture outlast the audio.** Hold the final image (the steady lamp) for about 2 s of silence after the fade.
- **Stop the captions at "I am free to choose my way" / "Sovereign".** Nothing after that is sung.

## Visual direction (suggested)

The style text describes a monumental lighthouse above a night ocean, "intimate yet immense". That is the same world as 002, so make this one read as its companion, not a repeat: **the view from inside the lamp room, looking out**, where 002 looks at the tower from outside. Keep the 002 palette.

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
REALMS_002B_SOVEREIGN_CoreReboot_L246.9-R254.8Hz_7.83Hz-theta_binaural_youtube.mp4
REALMS_002B_SOVEREIGN_CoreReboot_L246.9-R254.8Hz_7.83Hz-theta_binaural_vertical.mp4
REALMS_002B_SOVEREIGN_CoreReboot_L246.9-R254.8Hz_7.83Hz-theta_binaural_cut3m.mp4
REALMS_002B_SOVEREIGN_CoreReboot_L246.9-R254.8Hz_7.83Hz-theta_binaural_short.mp4
```

## Before it ships

- **Post kit:** `posts/realms/002B_SOVEREIGN.json` with `"binaural": { "protocol": "Core Reboot" }`.
- **QC:** run `freq:qc`, or its REALMS equivalent, and post only on READY.
- **By hand:**
  - one full watch on a phone with headphones
  - the one-earbud test (the beat should disappear)
  - listen to the last 10 s of every version: no cut-off word
- **Review:** send v1 back for review before posting.
