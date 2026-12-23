# REALMS

A 13-song affirmation series. Each track is one "realm" (a life area), sung in first person.

## Release order: the number is the release slot

**Each realm's number is its fixed release slot. Release goes strictly 001 → 002 → … → 012, then 013.** The owner set this order deliberately, and it is never rearranged.

Production does not follow that order. Songs are made whenever their takes are ready, so a realm can be finished long before its slot comes up. A finished realm waits until every lower number has been released.

### Rules for Duet and anyone else rendering or posting

1. **Never post a realm before every lower-numbered realm has been posted.** For example, 004 Genesis is finished, but it waits for 001, 002 and 003.
2. **The number always matches the realm.** Genesis is 004 in every title card, file name, caption, playlist position and post, whenever it is produced. Never renumber to match production order.
3. **Title cards, file stems and copy all use this number.** Example: `NDCH REALMS · 004`, `REALMS_004_GENESIS_…`.
4. **The full-series playlist runs in this order,** with the bonus (013) last.
5. **A realm can have more than one song.** Extra songs take a letter (002B, 002C) and post right after their number, in letter order, before the next number. The first song keeps the plain number.
6. When a realm is posted, put its date in the **Released** column below.

### Status (updated 2026-12-02)

| Slot | Realm | Produced (handed to Duet) | Rendered | Released | Notes |
| --- | --- | --- | --- | --- | --- |
| **001** | Abundance | ✅ 2026-11-29 | ✅ Rendered 2026-12-01 (v2, all five READY); [release files](https://github.com/NDCHVISION/NDCH-DREAMFORGE-ENGINE/releases/tag/realms-001) | — | **Next to release.** Take `aade0467`, binaural DreamForge. |
| 002 | Sovereign | ✅ 2026-11-29 (#248) | v2 render (2026-12-01) rejected by the owner 2026-12-12; to be rebuilt in the new REALMS style like 002B | — | On hold, new date pending (Dec 22): the Dec 15 uploads were flawed and are private on YouTube; do not release them or the v2 files. |
| 002B | Sovereign, second song ("I Belong to Myself") | ✅ 2026-11-29 | Inputs ready 2026-12-06 (song map, captions, -14 LUFS master, post kit); hero locked (Soldier); full-song CIRCUIT picture and covers still to make | — | Posts after 003 (owner, 2026-12-19: 003 is finished and keeps Wed Dec 30; 002B moves to Wed Jan 6 at the earliest, once READY). Take `159e6d2d`. |
| 003 | Infinite Mind | ✅ 2026-12-09 | Song package in progress (song map, Lucid Commander binaural, -14 LUFS master); photoreal CIRCUIT picture chosen | — | Take `26a42058` (4:37). Target Wed Jan 6 (moved Dec 13). |
| 004 | Genesis | ✅ 2026-11-28 (#243, #244, #247) | v1 reviewed, v2 ordered | — | Made first, as a pilot. Hold until 001–003 are released. |
| 004B | Genesis, second song ("Begin Again") | ✅ 2026-12-09 | Song archived only | — | Take `f4730f9a` (3:58), titled "003 PERP ADV" in Suno but sings the Genesis lyric. Posts after 004, before 005. |
| 005 | Mastery | — | — | — | Waiting for the owner's pick. |
| 006 | Sanctuary | — | — | — | Waiting for the owner's pick. |
| 007 | Magnetism | pick ready | — | — | |
| 008 | Momentum | pick ready | — | — | |
| 009 | Foresight | pick ready | — | — | |
| 010 | Flourishing | pick ready | — | — | |
| 011 | Legacy | owner's pick ready | — | — | |
| 012 | Freedom | pick ready | — | — | Series finale. |
| 013 | Bonus: Genesis "wrong style" (`36b47108`) | pick ready | — | — | Released after 012. Label it `REALMS 013 · BONUS`. |

"Produced" means the master, the binaural bed and the render orders are in `tracks/NNN_REALM/`.

## Pipeline

1. **Brief.** ChatGPT, in the project "NDCH UNIVERSAL PROMPT ARCHITECT", writes the realm brief.
2. **Package.** The Perplexity space "NDCH REALMS ADVANCED" turns it into the Suno package:
   - Title
   - Style (at most 950 characters)
   - Lyrics (at most 4,800 characters)
   - Exclude
   - Settings
   - Review
3. **Generate.** Suno, Advanced mode, v6, Max Mode on, Variety set to Normal.
   - Make 3 Creates, which gives 6 takes. Two Creates use the vocal sex the package suggests; one uses the other.
   - Title every take `PERP ADV <REALM> REALM`.
   - Weirdness and Style Influence are set per realm; see the table below.
4. **Score.** Every take is downloaded as MP3 and scored by `score_takes.py`, kept outside the repo. It measures:
   - how many of the sheet's words a speech model hears
   - whether the hook line lands
   - loudness and dynamic range
   - internal dropouts
   - length
   - whether the song ends softly or is cut off
   - **flavor**: how much the timbre changes from one 8-second section to the next, so an arrangement that moves wins a close call
5. **Pick.** The best take per realm, or the owner's pick when he has one.
6. **Binaural bed.** Choose a protocol per realm (see `FREQ_AUDIO.md`) and run `npm run freq:binaural`. Every check must pass. Match the song to each protocol's listed effect in `lib/binaural.ts`:
   - **Lucid Commander** (14.5 Hz): verbal clarity
   - **NeuroBlade** (16 Hz): persuasive power and verbal speed
   - **DreamForge** (9 Hz): creativity and emotional resonance
   - **Core Reboot** (7.83 Hz): calm responsiveness and listening
   - **Phoenix Coil** (2 Hz): emotional release
7. **Hand off.** Each pick gets a folder under `tracks/` holding the song, `lyrics.txt`, `style.txt` and `SONG.md`.
8. **Song map.** Run `scripts/songmap/songmap.py` on the master (not the binaural mix) to write `tracks/<id>/mv/songmap.json`: measured tempo, beats, downbeats, labelled sections and every lyric word's sung time. Every engine reads it; nobody estimates a timestamp. Setup and caveats: `scripts/songmap/README.md`.

## Reproducing a render

Everything a render was made from is in git; the videos are not. For each rendered track:

- **Inputs** in `tracks/<NNN>_<REALM>/`: the master in `songs/`, `lyrics.txt`, the binaural report, and in `mv/`
  `timing.json` (the captions, word by word), `sections.json`, `realm.json` (palette, look, Short and reel windows, gain),
  `song.json` (what `realms-prep` generated from those, as the renders read it), `songmap.json` where one was made, and
  `RENDER.md` (the commits, commands and settings the files came from).
- **QC** in `tracks/<NNN>_<REALM>/qc/`: one `<file>.report.json` per released file, written by `realms:qc`.
- **Videos** on the GitHub release `realms-<NNN>` (a draft until the owner publishes it), with every file's SHA-256 in
  that track's `DUET_ORDERS.md`. No MP4 or WAV over 50 MB goes into git. `remotion/public/realms/` stays ignored: it is
  a generated copy.

From a fresh clone (Node 20+, ffmpeg; `npm ci` for tsx):

```
npm run realms:prep -- 004                       # remotion/public/realms/004_GENESIS/song.json; says whether it matches mv/song.json
# download the five MP4s from the release realms-004 into dl/ and check them against DUET_ORDERS.md's SHA-256 list
npm run realms:qc -- 004 dl/*.mp4                # same checks, same verdict as qc/*.report.json
```

A track drawn on an animate plate (001) needs its plates to render, not to check: `realms:prep` falls back to
`--no-plates` and compares everything else.

## Labeling

Every REALMS track says which binaural bed it uses and at what frequencies. This applies wherever the track shows up: notes, files, video titles, descriptions and captions.

- **Label:** `REALMS 004 · GENESIS · Binaural: DreamForge · L 285 Hz / R 294 Hz · 9 Hz beat (alpha)`
- **Mixed audio file:** `REALMS_<NNN>_<REALM>_<Protocol>_L<left>-R<right>Hz_<beat>Hz-<band>_binaural.wav`, for example `REALMS_004_GENESIS_DreamForge_L285-R294Hz_9Hz-alpha_binaural.wav`
- **Videos:** the same stem with `_youtube` (16:9, full song), `_vertical` (9:16, full song), `_cut3m` (9:16, under 3:00, for Reels, TikTok and Facebook, opening on the sung hook), `_hook` (9:16, 15 to 25 s of the strongest hook, posted as its own reel that points to the full video) or `_short` (9:16, 59 s) added. Only the YouTube full versions open on the title card.
- **Post copy:** `posts/realms/<NNN>_<REALM>.json`, in the shared post kit (`posts/POST_KIT.md`): captions and hashtags on every post, 💪 not heart emojis, no promises about when the next one comes.
- **Copy:** name the protocol and the beat, e.g. "DreamForge binaural · 9 Hz alpha · best with headphones." Describe how the track feels, never an effect on health.
- **Bands:** delta under 4 Hz, theta 4–8, alpha 8–13, beta 13–30.

| # | Realm | Binaural | Left / right | Beat |
| --- | --- | --- | --- | --- |
| 001 | Abundance | DreamForge | 293.665 / 302.665 Hz (key-locked to A# major) | 9 Hz (alpha) |
| 002 | Sovereign | Core Reboot | 246.942 / 254.772 Hz (key-locked to A minor) | 7.83 Hz (theta) |
| 002B | Sovereign (second song) | Core Reboot | 246.942 / 254.772 Hz (key-locked to D major) | 7.83 Hz (theta) |
| 003 | Infinite Mind | Lucid Commander | 340 / 354.5 Hz (key unclear, protocol base kept) | 14.5 Hz (beta) |
| 004 | Genesis | DreamForge | 285 / 294 Hz | 9 Hz (alpha) |
| 004B | Genesis (second song) | DreamForge | 293.665 / 302.665 Hz (key-locked to G minor) | 9 Hz (alpha) |

## Picks (2026-11-28)

| # | Realm | Take | Length | Score | Lyrics heard | Flavor | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 001 | Abundance | `aade0467` | 4:58 | 90.4 | 99% | 0.43 | owner's favourite (PERP); binaural DreamForge; series opener; see `tracks/001_ABUNDANCE` |
| 002 | Sovereign | `e645755b` | 5:23 | 85.8 | 96% | 0.43 | owner's pick (PERP 1); binaural Core Reboot; see `tracks/002_SOVEREIGN` |
| 002B | Sovereign | `159e6d2d` | 7:05 | 78.9 | 89% | 0.54 | owner's second Sovereign pick (ChatGPT take); binaural Core Reboot; cut off at the end, so every version fades; see `tracks/002B_SOVEREIGN` |
| 003 | Infinite Mind | `26a42058` | 4:37 | | | | chosen 2026-12-09; see `tracks/003_INFINITE_MIND` |
| 004 | Genesis | `5ddb2136` | 3:27 | 87.9 | 89% | 0.42 | made first as a pilot (release slot 004); binaural DreamForge; see `tracks/004_GENESIS` |
| 004B | Genesis | `f4730f9a` | 3:58 | | | | owner's second Genesis pick ("love that version"); made in the Infinite Mind Create; binaural DreamForge; see `tracks/004B_GENESIS` |
| 005 | Mastery | — | | | | | waiting for the owner's favorites |
| 006 | Sanctuary | — | | | | | waiting for the owner's favorites |
| 007 | Magnetism | `3a94d9c9` | 3:07 | 85.0 | 99% | 0.36 | hard stop at the end, needs a short fade |
| 008 | Momentum | `56c82030` | 3:00 | 90.9 | 91% | 0.34 | 3 of 6 takes scored |
| 009 | Foresight | `e15d0ca1` | 3:17 | 87.9 | 100% | 0.39 | |
| 010 | Flourishing | `29202578` | 2:58 | 83.0 | 89% | 0.34 | flattest realm; clean fade |
| 011 | Legacy | `f5cf6e48` | 3:18 | 92.2 | 99% | 0.39 | owner's pick; widest dynamics in the set |
| 012 | Freedom | `634c17ad` | 4:10 | 89.4 | 97% | 0.36 | over 3:00, so it needs a short cut for Reels |
| 013 | Bonus | `36b47108` | 2:58 | 92.0 | 97% | 0.29 | Genesis with the wrong style; owner likes it |

Alternates worth a listen:

- **Legacy:** `f5488d70` (93.2, flavor 0.44) and `013d2add` (flavor 0.46, the highest in the set)
- **Freedom:** `fb6b540a` (4:35, more dynamics)
- **Genesis:** `ef9c2eb1` (88.8)

Song pages are at `https://suno.com/song/<full id>`. The full IDs are in each track's `SONG.md`.
