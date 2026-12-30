# 031 SAME IRON, re-cut v4 (34.6 s)

Built Dec 29, 2026 from the clean stems plus nine free-lane hand stills, 0 credits. Owner asked: her fingers melted into one, and there were bad edits.
The voice lines are unchanged, word for word.

SHA-256: `250c51f52a7c4b46a86599fbcd309f09888a9d86e39e879f0250ed24d3de40d6` (58 MB, not committed). H.264 1080x1920, 13 Mbps, -14.1 LUFS, peak -1.8 dBFS.

**The idea: the same palm.** One open hand holds the shackle, the key, the raw iron, then nothing. What it holds changes on the word; the hand never does.

| File | What it does |
| --- | --- |
| `up.py`, `plates.py`, `fixmask.py`, `plates2.py` | Run in this order. One master hand plate; each object moved onto it; crossbar for the shackle; her own wall behind the hand (the last hand matte is rembg `isnet-general-use`, plus the sleeve) |
| `tl.py`, `w.py` | Line times, word times |
| `cut31.py` | Picture: 21 shots. `python3 cut31.py out.jpg 1.0 2.5` for stills, `python3 cut31.py plate.mp4` to render |
| `mix31.py` | Sound: same duduk take, landings for each object, silence before the open hand |
| `ass31.py`, `c31.ass`, `go31.sh` | Captions, master |
| `gate.json` | Release gate report (PASS) |

Stills: prereleases `free-same-iron-hands` and `free-same-iron-hands-2` (Z-Image, seed 512). Paths point at the machine it ran on.

## What was wrong with the live cut

| Time | Fault | Now |
| --- | --- | --- |
| 0:30 to 0:36 | Fingers fuse and thicken, ore floats above the palm | New hand, five fingers in every hand shot |
| 0:22 | Her hand jumps on the mold | Shot dropped |
| 0:07 to 0:18 | The shackle and key change shape | One shackle, one key |
| 0:08 to 0:41 | Three shots held 10 to 12 s | Longest composition 2.4 s |
| 0:00 | The key glows before the pour reaches it; stray glowing hook | Key stays cold until the metal arrives; hook painted out |
| throughout | Captions up to 2 s behind the voice | On the voice onsets |

Reviews: `reviews/031_SAME_IRON/`.

## Where it goes

The old cut is live on TikTok, YouTube, Instagram and (per the kit) LinkedIn. Facebook is booked with the OLD file for Thu Dec 31, 11:00 AM CT: swap before then, as plain 031.
A repost where the old cut is live is `031 II` (docs/NUMBERING.md) and needs a cover with the numeral.
