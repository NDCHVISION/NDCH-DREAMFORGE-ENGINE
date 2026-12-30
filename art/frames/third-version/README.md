# FRAMES (024 II), third version: 13.2 s (cut 10)

Replaces cut 7. It is a repost, so it is **024 II** on the cover, in the video and in the titles where the first cut is live, and the cover carries the velvet R.

**Why the ending changed (owner, Dec 29, 2026):** "The lenses were always clear" did not land. So what? It now says what to do: "Take them off. Finish what you started."

**Directing idea:** the copies took the glasses. They never had his hands. It opens and closes on the same hammer strike.

| Time | Picture |
| --- | --- |
| 0.0 | Hammer hits chisel; "They can copy" |
| 0.31 | His face in the blue frames; three copies appear in the lens and all put them on |
| 1.8 | "The color": the copies light blue, then a hall of them |
| 2.9 | "The weight": the glasses beside a chisel and fresh stone chips |
| 3.95 | "The exact angle": his profile tilts, then the hall |
| 5.25 | Over his shoulder: focus leaves him and lands on them |
| 7.1 | Into his lens until they are all there is and they blur too |
| 9.24 | Music stops. His hand is on the glasses |
| 9.98 | On "off" they are gone: his eye, bare |
| 11.0 | Hands, chisel, hammer raised: "Finish what you started." Strike on the last word, which runs into frame one |

**Checks (Dec 30, 2026):** 1080x1920, 24 fps, H.264 15 Mbps, -14.1 LUFS, -1.9 dBTP, release gate PASS. SHA-256 `a146768071a5ec102ffe24065f6b9a5f4eaab864cc1cf154a11602e9de498858`.

**Gemini Neon, every cut:** second version 6.2, cut 3 7.3, cut 4 7.4, cut 6 7.4, cut 7 6.2, plan for cut 8 7.5, cut 8 7.2 (would publish), cut 9 7.0 (would not publish as is: glasses arm brushing the brow, last line). Cut 5's 8.0 came from a model not confirmed as Neon. **Cut 10 has no score.** It answers the cut 9 notes that needed no new footage: the brow contact is cut out, the glasses arrive by 0.31, the shot with one pair missing is gone, and the copies' glasses no longer glow.

**What Gemini still says makes it a 9:** a last line that ties the copying to the craft (+0.8, needs a voice line). Gemini offered "They can't copy the hands." Astra 6.3 (Dec 30) scored "They can't copy your hands." 9.5 and "Finish what you started." 7.5. **Owner's call.**

**New footage:** `clips/shot1_glasses_off.mp4` and `clips/shot2_hammer_strike.mp4`, made in the Gemini app on the owner's Pro plan, prompts approved Dec 30. `clips/slab_chisel.jpg` is the original slab frame with a chisel painted in; only the chisel and chips are used. Voice: the house narrator, `vo-024-frames-ending`.

**Lessons:** a title card in a silence reads as the end. A payoff object (here the chisel) has to be seen early. Hands on glasses bend them in most takes: start with the hand already gripping, and cut from the grip to the bare face.

**Cover:** `assets/covers/024_II_FRAMES_vertical.png`, with the R in `assets/covers/re-release/` (`cover_ii.py`).
**Not done:** owner's yes on the video and cover, post kit, scheduling.

**Rebuild:** `focus.py` loads the shared helpers from `render.py`. Paths point at the machine it ran on.
