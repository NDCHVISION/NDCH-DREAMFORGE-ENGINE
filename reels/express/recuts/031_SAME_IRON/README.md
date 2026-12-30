# 031 II SAME IRON, re-cut v6 (34.9 s)

Built Dec 29, 2026 from the clean stems plus nine free-lane hand stills, 0 credits. Owner asked: her fingers melted into one, and there were bad edits.
The voice lines are unchanged except the last: "Because you know..." is trimmed to "Because..." (Astra 6.3, 2026-12-30, 9.5 on the loop against 7.5; 7 against 9 on a single watch).

SHA-256: `bb55ca6885539c5f52055b976889b841badd0dae35f46d554a6306f3d18f6435` (`031_II_SAME_IRON_ndch_reel_v6.mp4`, about 59 MB, not committed). H.264 1080x1920, 13 Mbps, -14.0 LUFS, peak -1.5 dBFS.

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

## v5 (owner, Dec 29: "I liked it better but there was no smelting scene")

- The crucible is back: she stands over it as it flares on "that wound a child", and the molten metal fills the frame on "So cast the key". `up5.py` sharpens that take (run it before `cut31.py`; frames go in `e5/`).
- The title moved off "You are the hand" (it made a false ending) onto the cooled key.
- The third shackle shot is a travelling close-up, not the same view again.

## Where it goes

The old cut is live on TikTok, YouTube, Instagram and (per the kit) LinkedIn. Facebook is booked with the OLD file for Thu Dec 31, 11:00 AM CT: swap before then.
The owner labels newer editions of a released or scheduled piece `II` (Dec 29, 2026), so this one is `031 II` and needs a cover with the numeral.

## v6 (Dec 30)

- "So cast the key" now shows the iron running to the key and filling it. The hazy fire close-up is gone; the crucible stays, once, on the wound line.
- The first empty hand has its own framing, and the second turns slightly.
- The loop reads as one sentence: "Because... You know exactly how to hurt them."
