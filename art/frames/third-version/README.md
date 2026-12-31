# FRAMES (024 II), third version: 13.1 s (cut 11)

Replaces cut 10. It is a repost, so it is **024 II** on the cover, in the video and in the titles where the first cut is live, and the cover carries the velvet R.

**Why the ending changed (owner, Dec 29, 2026):** "The lenses were always clear" did not land. So what? It is now "Take them off. They can't copy your hands." (Cut 10 said "Finish what you started"; Gemini and Astra both called that generic.)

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
| 9.95 | One take, quicker past the brow: they come off and his eye is bare |
| 10.86 | "They can't copy your hands." Hammer raised, title in the empty corner |
| 12.42 | The strike lands as "hands" ends; dust hangs, then frame one |

**Checks (Dec 30, 2026):** 1080x1920, 24 fps, H.264 15 Mbps, -14.2 LUFS, -1.9 dBTP, release gate PASS. SHA-256 `a949387f6c6351a7e76f647fc7adaa179c87ea260dc09f5427807ee1ce37dfe2`.

**Gemini Neon, every cut:** second version 6.2, cut 3 7.3, cut 4 7.4, cut 6 7.4, cut 7 6.2, plan for cut 8 7.5, cut 8 7.2 (would publish), cut 9 7.0 (would not publish as is: glasses arm brushing the brow, last line). Cut 5's 8.0 came from a model not confirmed as Neon. Cut 10: Gemini 6.5, Astra 6.3 8.1 (sound heard); both would hold it for the last line.

**Cut 11 against cut 10, both orders (rule 45):** Gemini Neon picks cut 11 both ways, 7.8 to 7.3 and 8.0 to 7.0. Logged in `reviews/order-test/log.json`. An earlier build of cut 11, which cut to black on the strike, was a tie: Gemini picked whichever clip came second. Its notes said the new line was better and the full strike with a ring-out was better, so the final cut has both. Astra 6.3 also picks cut 11 both ways, 8.9 to 8.2 and 8.5 to 7.7.

**Fixed in cut 11:** the last line; the glasses come off in one continuous take (cut 10 jumped); most of the stone burst moved from the hammer head to the chisel tip; bolder captions on the hammer shots; the title out of the way of the impact.

**New footage:** `clips/shot1_glasses_off.mp4` and `clips/shot2_hammer_strike.mp4`, made in the Gemini app on the owner's Pro plan, prompts approved Dec 30. `clips/slab_chisel.jpg` is the original slab frame with a chisel painted in; only the chisel and chips are used. Voice: the house narrator, `vo-024-frames-hands`.

**Lessons:** a title card in a silence reads as the end. A payoff object (here the chisel) has to be seen early. Hands on glasses bend them in most takes: start with the hand already gripping, and cut from the grip to the bare face.

**Cover:** `assets/covers/024_II_FRAMES_vertical.png`, with the R in `assets/covers/re-release/` (`cover_ii.py`).
**Booked (Dec 30):** YouTube and X Jan 14, Facebook Jan 23. Instagram and TikTok are not booked; see the note in `posts/reels/024_FRAMES.json`, which holds the Astra-checked copy.

**Rebuild:** `focus.py` loads the shared helpers from `render.py`. Paths point at the machine it ran on.
