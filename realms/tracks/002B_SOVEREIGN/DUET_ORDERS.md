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

## Hero: changing to the keeper (owner's call, 2026-12-06)

> **Update 2026-12-06:** Dr. Nkrumah asked to replace the Soldier ("the hoodie is probably redundant") with a figure without a hood. The storm cut uses a coat-wearing Mixamo keeper (`keeper.glb` and `keeper_<move>.glb`, from `bind.mjs`, kept out of git); see `mv/SHOTS.md` → The keeper. Until those files exist, the scene falls back to the Soldier stand-in. The section below is the earlier lock, kept for the record.
>
> **Keeper locked 2026-12-07: Alex (Mixamo `Ch18_nonPBR`): black jacket, peaked cap, no hood.** The owner picked him. To rebuild his files (never commit them):
> export Alex once **with skin** (T-pose) and each move **without skin**, 30 fps, In Place where Mixamo offers it, then
> `node bind.mjs <out> Alex.fbx anim_keeper_<move>.fbx ...`, copy `keeper_*.glb` into `freq/circuit/` and copy `keeper_idle.glb` to `keeper.glb`.
>
> | Scene move | Mixamo animation |
> |---|---|
> | walk (and walk_wind) | Walking (Male Standard Walk), In Place |
> | climb | Ascending Stairs, In Place |
> | push | Opening Door Inwards |
> | pushout | Open Door Outwards (keeps its own steps through the gallery door) |
> | crank | Working On Device |
> | brace | Pushing (Pushing A Heavy Object), In Place |
> | grip | Holding Idle |
> | look | Unarmed Idle Looking Ver. 1 |
> | idle | Breathing Idle |
>
> The scene scales any rig to 1.80 m (Mixamo comes in centimetres). It removes the hips' first-to-last drift from push, brace, climb and crank,
> and its shots aim at his hips, not his root.

### Earlier: the Soldier (locked in round 3)

**002B's hero is the Soldier, as approved in review round 3. Do not swap him for David or any other character.**

- **Model:** `freq/circuit/Soldier.glb`, which `freq/circuit/setup.sh` downloads from the three.js r170 examples. It is a Mixamo character, so the same rules as David apply: fine to use in the video, never commit the raw file (`.gitignore` already blocks `*.glb`).
- **Look:** keep it exactly as in round 3, an ink-black silhouette with the gold rim light from the lamp. No face is shown.
- **Rendering:** `realms_002B.html` uses the Soldier by default. Do not pass `?hero=` on any 002B render, whether it's a test or a final.
- **Changing it** takes Dr. Nkrumah's say-so. A different hero means a new test render and review before any full render.

## What 002B needs that 002 has

Make these new for 002B. The 002 files are the model:

- ~~`mv/timing.json`, `mv/sections.json` and `mv/realm.json`~~ **Done 2026-12-06** (with `mv/songmap.json` and `mv/run/master_audio.sh`); see `mv/RENDER.md`. `bpm` is 77, as measured (the style text says 78).
- ~~`posts/realms/002B_SOVEREIGN.json`~~ **Done 2026-12-06** (draft, passes `npm run posts -- --check`; location Fastnet Lighthouse; no schedule set).
- **Covers: still to make** (ChatGPT, Master Cover Architecture, NDCH logo on every cover).
- **The full-song picture: rebuilt as the storm cut (2026-12-06), waiting for review** (see `mv/SHOTS.md`; preview on branch `claude/realms-002b-storm-review`). The first full-song cut (#387) was judged static. **Hero: changing from the Soldier to a coat-wearing Mixamo keeper, at the owner's request (2026-12-06);** the preview still uses the Soldier stand-in until the keeper files are in.

~~**Tooling:**~~ **Checked 2026-12-06: nothing to change.** `lib/post-kit.ts` (`POSTING_ID`, `findPost` "realms 2b"), `realms:prep -- 002B` and `realms:qc` (which finds the track through `findPost`) all accept "002B".

## The ending: fade every version

The take is cut off mid-phrase at 7:05 ("Sovereign… the ocean—"). To hide that:

> **Measured 2026-12-06, replacing the estimates first written here.** The song map and the separated vocal put "I am free to choose my way" at 6:57.4–7:01.09, one "Sovereign" at about 7:01.7 and the cut-off "The ocean—" at 7:03.56. A fade from 6:59 would have faded out "to choose my way".

- **Fade from 7:01.1 to 7:03.4,** right after "I am free to choose my way", so it is silent before "The ocean—". It is built into the release WAV (`mv/run/master_audio.sh`); don't fade again at mux.
- **Let the picture outlast the audio.** Hold the final image (the steady lamp) through the silence to the song's own end, 7:04.76, a 1.4 s hold. The full videos must match the song's length for `realms:qc`, so the hold is 1.4 s, not 2 s.
- **Stop the captions at "I am free to choose my way".** The "Sovereign" after it sits under the fade and is not captioned. `mv/timing.json` already stops there.

## Visual direction (suggested)

The style text describes a monumental lighthouse above a night ocean, "intimate yet immense". That is the same world as 002, so make this one read as its companion, not a repeat: **the view from inside the lamp room, looking out**, where 002 looks at the tower from outside. Keep the 002 palette.

- **Intro (0:00–0:47.6, measured):** instrumental; the first sung line, "There is a place within me", starts at 0:47.6. Ocean, the four-note piano motif, the tower in silhouette.
- **Verses:** the water moves and the tower does not.
- **Choruses:** the lamp turns and the beam sweeps.
- **Instrumental passages (measured: 2:41–3:18.6 and 5:05–5:12):** slow wide shots. Leave them without captions.
- **Bridge and breakdown (5:12.1–6:34.8):** move in close on the lamp room. One affirmation line at a time, in step with the rhythm.
- **Final chorus (6:36.7, on the bar line at 6:37.76):** widest shot, full beam.

Keep the motion slow throughout.

## Cuts

The full song runs 7:05. Timings are from a transcription of the master.

- **YouTube:** the full song, faded as above, 7:04.76 with the picture held.
- **Reels, TikTok, Facebook (`_cut3m`):** run from **4:20.31 to 7:03.4 (2:43.1)**. It opens on chorus 2's "I belong to myself", then the bridge, the breakdown ("I direct my attention…"), and the final chorus, with the fade above. *Changed from 4:08:* opening on "Let the waters rise and fall" fails `realms:qc`'s "opens on the hook" check, the rule every REALMS reel cut follows since 002 was re-cut (PR #265).
- **Short (`_short`, 57.8 s):** run from **6:05.23 to 7:03.03** (bar-locked by `realms:prep`), with a 0.5 s tail fade: "I protect what matters… I trust myself to choose, even when I do not know", then the final chorus, with the fade above.

The captions in each cut must match the audio exactly.

## Naming

```
REALMS_002B_SOVEREIGN_CoreReboot_L246.9-R254.8Hz_7.83Hz-theta_binaural_youtube.mp4
REALMS_002B_SOVEREIGN_CoreReboot_L246.9-R254.8Hz_7.83Hz-theta_binaural_vertical.mp4
REALMS_002B_SOVEREIGN_CoreReboot_L246.9-R254.8Hz_7.83Hz-theta_binaural_cut3m.mp4
REALMS_002B_SOVEREIGN_CoreReboot_L246.9-R254.8Hz_7.83Hz-theta_binaural_short.mp4
REALMS_002B_SOVEREIGN_CoreReboot_L246.9-R254.8Hz_7.83Hz-theta_binaural_hook.mp4
```

The `_hook` (6:36.6–6:54.6, 18 s, the final chorus) is added because every REALMS song posts one (`realms/README.md` → Labeling, and the post kit requires `hook_reel`).

## Before it ships

- **Post kit:** `posts/realms/002B_SOVEREIGN.json` with `"binaural": { "protocol": "Core Reboot" }`.
- **QC:** run `freq:qc`, or its REALMS equivalent, and post only on READY.
- **By hand:**
  - one full watch on a phone with headphones
  - the one-earbud test (the beat should disappear)
  - listen to the last 10 s of every version: no cut-off word
- **Review:** send v1 back for review before posting.
