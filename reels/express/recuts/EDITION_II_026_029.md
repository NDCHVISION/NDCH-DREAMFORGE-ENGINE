# 026 to 029, edition II: recut, then given new shots (Jan 1, 2027)

Owner, Jan 1: recut the older weak reels in the newer style rather than writing new stories; later the same day, "yes recreate them", a new INVENTORY cover that is not a frame from the video, and both reviewers on the finals. New shots came from free routes, nothing was paid for. **None of these is posted or scheduled; each needs the owner's yes.**

All four: 1080x1920, 30 fps, 13 Mbps, -14 LUFS (within 0.1), true peak under -1.5 dBTP, no more than two brightness jumps in any second.

| Reel | Old | Final | The one directing idea | What the new shots do | Astra 6.3, old then new | Gemini Neon, old then new |
| --- | --- | --- | --- | --- | --- | --- |
| 028 RUN | 35 s | 21.4 s | The real wheel runs; the copy stands dead | Iron turns to clay on "Perfect copy"; a row of clay copies; his hands on the spanner under "Not the work"; hands start the wheel on "Build the next one" | 6.4 to **8.7** | 4.0 to **7.5** |
| 027 BEARING | 35 s | 24.7 s | The chain breaks for good on "breaks a pattern" | A hand pulls the medallion out of the crack on "You do"; ends on the chain | 7.3 to **8.5** | 5.0 to **7.0** |
| 029 PRESENCE | 45 s | 29.0 s | Her living face against the same face as a shell | Alone in the kitchen, the smile goes; the hollow back is held for "what lives behind it" | 6.2 to **8.5** | 3.2 to **7.2** |
| 026 INVENTORY | 30 s | 21.5 s | The light dies, then each thing is found in the dark | A hand for the chair, the cup and the door | 4.9 to **8.4** | 2.0 to **7.0** |

How to read the scores: one fresh chat each. Astra saw the old cut first, Gemini the new cut first, so the new cut won from both positions. Gemini's are from the looped versions; Astra's are from just before the loops were added. After Gemini's round, BEARING, RUN and PRESENCE each got a small seam fix that was not scored again. A single score moves by about half a point between runs. **None is at a 9 yet.**

**Endings and loops (owner, Jan 1):** each now closes on its own name and runs back into its first frame, and all four pass the loop check (they failed before, as did the originals). INVENTORY: the light comes back. BEARING: the broken chain begins to stir. RUN: his hand is on the wheel again. PRESENCE: her eyes arrive where they started. Rule: `LOOPING.md`, "Recuts".

The release gate passes on 026, 027 and 029. On 028 it reports one line, "Not the work that keeps it turning": that is the reel's original spoken line and is meant literally, so the caption matches the voice.

**INVENTORY cover:** new art (`art/inventory-ii/`), the three gifts held out in two worn hands, gold in the cracks. Astra 8.7, Gemini 7.5; the last shading pass scored 7.2 on Gemini, inside the usual wobble, and was kept because it fixes the evenly lit fingertips both had flagged.

## Worth keeping

- **Start from the finished file, not the release's `_FINAL`** (found Jan 2, after the owner noticed missing music). See "Correction" below.
- **Voice only inside the finished mix?** `sep.py` (Demucs) took PRESENCE and INVENTORY down to near silence between lines. Subtracting the known song failed: the mix used another take.
- **Spend the big event once.** BEARING's first recut replayed the chain break three times and it lost its force.
- **Work the stills.** They are 1088x1920 where the clips are 720x1280, so close-ups come from the stills and movement from the clips.
- A glow outline reads as a filter. A plain silhouette does the same job.
- Keep the caption shading neutral on skin: the warm scrim in `lib.py` left a grey smear on faces.
- **Show the cause, not just the result.** RUN rose when the hands on the spanner moved under "Not the work": shape, then hands, then it turns.
- **A cover is its own picture.** The owner rejected the frame lifted from the reel. Make the cover from the idea of the line, not from a shot.
- **Hands held palm up show finger pads, not nails.** Ask for that in the prompt, and let the scene's own light fall off across the fingertips or they look like toes.
- **The end title waits for the last caption to clear.** Check the final two seconds frame by frame.
- Save the hollow back of a mask for the line about what is behind it. Shown early, it is spent.

Shared code: `lib.py` (picture), `snd.py` (voice, music, mastering, captions), `srt.py`, `flash.py`, `sep.py`. Each reel's folder holds `tl.py` (times), `cut.py`, `mix.py`. Paths point at the machine they ran on.

Covers: `assets/covers/0NN_II_*_vertical.png`, with the R in `assets/covers/re-release/` (built by `edition_ii.py`).

- **Watch a walking figure's head from behind.** PRESENCE's hallway shot turned her head too far to the left against her walk, and the owner called it AI at once. It had been clipped out once and came back in a later cut. Before showing any cut, step through every shot of a person walking away: the head follows the body. Trim the bad part or drop the shot, and when a cut reuses a source clip, check its earlier trims.
- **Real against perfect.** PRESENCE's best moment is a plain kitchen shot of her set against the polished face: the contrast carries the story.

## Correction, Jan 2: two recuts started from the wrong original

The owner noticed music was missing. Checking every original against its song showed:

| Reel | What the recut was made from and compared with | The finished reel |
| --- | --- | --- |
| 026 INVENTORY | `NDCH_032_INVENTORY_FINAL.mp4` on the release, an early render from Oct 26 with almost no music | The later hand edit (36 s), with the counting song throughout **and a different script**: "The coat still on the chair. The cup still warm. The door that still opens. Easy to miss in daylight. Most of us only count them after." The post kit has the finished words |
| 029 PRESENCE | The release's Oct 26 render, before its song was chosen | The later edit (42.5 s), with "Room Behind a Wall" throughout |
| 028 RUN | The right reel, but the wrong song: `music/NDCH_034_RUN/chosen.mp3` (`run_bed`) is an earlier bed | "Ostinato de Bois" (`suno-archive` release) |
| 027 BEARING | Right reel, right song | Same |

So the "old" scores above for 026 and 029 belong to those early renders. An earlier line here called the recut's INVENTORY words the published ones; that was wrong.

**Gemini, Jan 2, against the finished reels (old, new):** INVENTORY 4.0, **7.0**. PRESENCE 4.5, **7.0**. BEARING 5.2, **6.7**. RUN tight, both orders: 4, **7** and **7.5**, 6.5. The recuts still win; RUN is the least certain. One order only for the first three.

**Music taken out on purpose:** silence when the light dies and on "Count them now" (INVENTORY), on "Dead engine" (RUN) and under the big question (BEARING); PRESENCE's piano darkened. Together that is more than the reels need: INVENTORY loses about 5 of 21 seconds. **By mistake:** RUN's song.

**Rule:** before recutting, match the original's audio against the song on record, and its words against the post kit. If either misses, it is the wrong file.

## v3, the free changes (Jan 1, late)

The files listed in `README.md` are now v3. What changed and what both reviewers said: `docs/FREE_TEN.md`. All four pass the loop check; the gate result above is unchanged.

## Post copy, edition II (wording by Astra 6.3, NOT scheduled)

| Reel | Caption | First comment |
| --- | --- | --- |
| 026 II INVENTORY | Someone held you up. / Someone kept it warm. / Someone left the door open. // You know their names. | None of it was owed. |
| 027 II BEARING | You remember every word they said. / You forget everything you did right. // They don't get credit for where you turn. | They hurt you. You found your way out. |
| 028 II RUN | They took the shape. / They couldn't take the engine. // Let them copy. | A mold never tightened a bolt. |
| 029 II PRESENCE | You know their voice. / Their laugh. / The way they cross a room. // You still might not know them. | You can share a roof and still be strangers. |

One slash is a line break, two a blank line. Goes into the post kits, with hashtags and X, once the owner sets dates.

## What would still take each to a 9

Both reviewers ask for one more human shot per reel. Not made; each would need the owner to see the prompt first.

1. **028 RUN:** two identical wheels pushed by the same hands. One knocks to a stop, the other keeps turning. For "Perfect copy. Dead engine."
2. **029 PRESENCE:** she closes her own door, the smile going as the gap narrows, and we are left outside. Also: her face in the kitchen shot does not fully match the cast face.
3. **027 BEARING** and **026 INVENTORY:** a longer unbroken human action, so the hands are seen doing the whole thing and not only arriving.

025 PARALLAX was looked at and left: five near-identical dark shots and no people. It needs new footage, not a recut.
