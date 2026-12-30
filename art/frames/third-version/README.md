# FRAMES (024), third version: 13.5 s (cut 7)

Replaces the second version, which was never posted. Original clips, stills, narration and song; no paid generation.

**Why:** owner, Dec 29, 2026: only the best iteration goes out, in the newer editing style. Gemini (Neon) gave the second version 6.2: one grid held for 8 s, and the glasses bend into a hoop as they come off.

**Directing idea: focus.** He goes soft as the copies turn sharp. When the glasses come off, everything clears.

| Time | Picture |
| --- | --- |
| 0.0 | His eye behind the blue frame; three figures appear in the lens and one lights up |
| 0.95 | The figure wears his glasses; on "the color" all three light, then a hall of them |
| 2.9 | "The weight": the glasses land on stone |
| 3.95 | "The exact angle": his profile tilts, and the whole hall tilts with it |
| 5.25 | Over his shoulder: focus leaves him and lands on them |
| 7.1 | Into his lens, until they are all there is and they blur too |
| 9.40 | Music drops out. The title hits alone in the dark |
| 10.02 | He takes hold of the glasses |
| 11.29 | His hand sets them on the stone; "The lenses were always clear" |
| 12.49 | One push into the lens, cut straight to his lens and frame one |

**Checks (Dec 29, 2026):** 1080x1920, 24 fps, H.264 15 Mbps, -14.1 LUFS, -1.9 dBTP, release gate PASS. SHA-256 `80177a71b1ed279030387425c8578dc1f9484d9184f12a5af87412bfb5166777`.
**Fixed in picture:** garbled lettering inside the glasses, gold hinge that did not match between shots, light bars on the figures replaced by the real frames.
**Gemini (Neon):** cut 3 scored 7.3 (hook 8, picture 7, pace 7.5, story 7.5, sound 8, captions 7, ending 6). Its four notes are answered in cut 4: the second hand is cut out, the loop is a straight lens-to-lens cut, the weight shot sits in the same dark, and the last captions have a darker floor. Cut 4 scored 7.4 (hook 8, picture 7.5, pace 7, story 8, sound 7.5, captions 8, ending 5.5). Three rounds is the cap. Cut 5 answers that last review (the removal is shown, 1 s less at the end, one push into the loop, the crowd closes in each time, captions cut in) and has not been scored.
**Cut 6 scored 7.4** (hook 8.5, picture 8, pace 7.5, story 7, sound 6.5, captions 8, ending 6). Cut 5 was also reviewed (8.0), but the Gemini model was not confirmed as Neon, so don't compare that number.

**What Gemini says makes it a 9 (rule 44), and where each stands:**

| Change | Points | State |
| --- | --- | --- |
| Take the title off the end, trim the tail, cut straight into frame one | +0.5 | Tried in cut 7 and wrong: the title in the silence reads as the end |
| Show him fully taking the glasses off, eyes sharp, then the glasses on stone | +0.4 | **Needs one new shot.** The original clip bends the frames into a hoop. Prompt goes to the owner first |
| Whoosh on both lens pushes, music drop before "Take them off", hard clink on stone | +0.4 | Done in cut 7 |
| Darken and cool the "weight" shot | +0.3 | Done in cut 7 |

**Cut 7 scored 6.2** (Neon, Dec 29; hook 7, picture 7.5, pace 7, story 5, sound 7.5, captions 6.5, ending 3). The review prompt told Gemini the owner found the last line flat, so read it with that in mind. Extra round: the owner asked what makes it a 9.

**The owner's note, and he is right:** "The lenses were always clear" does not land. So what? It answers the metaphor and leaves the viewer with no cost. Moving the title into the silence made it worse: it reads as the end of the video, between the setup and the turn.

**Ending proposed for cut 8** (Astra 6.3, Dec 29, its pick, 9.5): "Take them off. They copied your frames. You stopped building." The title goes back to the last half second. Gemini agrees on the shape: say what it cost him, show his bare eyes and hands building, and stop ending on the glasses.

**Cut 8 needs:** two voice lines in the house voice, one shot of the glasses coming fully off, one shot of his hand going back to an unfinished stone. All wait on the owner's yes.
**Free fixes for cut 8:** title to the last 0.5 s; trim the hall by about 0.5 s; the pale, faceless head on the left figure at 1.0 to 1.5; the fingertip on the right edge at 3.0 to 3.5; the reflection growing past the lens at 7.5 to 8.0.
Also in cut 7: the arm of his glasses is clean and blue in both side shots.
**Cover:** `assets/covers/024_FRAMES_vertical.png` (artwork from ChatGPT, set in the locked template by `cover.py`; geometry PASS). The old cover is `_vertical_alt`.
**Not done:** owner's approval, scheduling.

**Rebuild:** `focus.py` loads the shared helpers from `render.py`. Paths point at the machine it ran on.
