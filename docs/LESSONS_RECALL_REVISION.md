# Lessons: THE RECALL revision (Dec 22 to 23, 2026)

The owner asked for the whole RECALL series to be revised overnight after S1's reel posted weak numbers and scored 4.5/10 from Gemini. Reviews: Gemini (Neon, Roman Banks profile), 540p review copies, the house prompt in `.claude/skills/gemini-review/`. Three rounds per reel, as the skill says.

## Scores

| Reel | Start | Rounds tonight | Final | Final file (upload name) |
|---|---|---|---|---|
| S1 | 4.5 (v9, live on YouTube) | 6.8, 7.4, 7.5 | 7.5 | `All_The_Stories_Belonged_To_The_Sky_NDCH_The_Recall_S1_9x16_v10.mp4` |
| S2 | 6.0 to 6.5 (v5 to v7) | 6.5, 6.2, 6.0 | about 6.2 (inside Gemini's noise) | `What_Are_You_Still_Holding_Alone_NDCH_The_Recall_S2_9x16_v5.mp4` |
| S3 | not reviewed before | 6.5, 6.5, 6.8 | 6.8 | `Who_Caught_You_When_You_Fell_NDCH_The_Recall_S3_9x16_v5.mp4` |

All three: H.264 1080x1920, 11.5 to 12.9 Mbps, -14.1 to -14.4 LUFS, true peak -1.7 to -3.2 dBTP, loop seam (first vs last frame mean difference) 1.0 to 1.6.

## Template v2.x (what changed, shared by S1 to S3)

1. **Frame one carries its text.** The hook sentence, header and name card are on screen at full strength on frame one, so the loop lands on the same picture it started with. (S2 v9's "loop blocker" was frame one having no text: the type eased in over 0.15 s.)
2. **Loop through dark, never a double exposure.** The last 0.8 s sinks the last slide to 8 % and rises out of it into frame one. Two different compositions crossfading read as a ghost.
3. **Re-frames step in, never back out.** On the beat grid, each re-frame is a 0.28 s eased push one step closer (+0.10 to +0.13 zoom). Alternating tight/wide read as a "scale pop".
4. **Name card above the line** (y 1080), out of the platforms' UI zone; subtitle 40 px.
5. **Header always on dark**: a top band of 0.72 to 0.86 over 400 to 460 px.
6. **Captions inside 80 % of the width** (S3), clear of the right-hand buttons.
7. **End 0.6 s after the last line.** S3's held-back closing question (built for the old 4.4 s end card) was being cut: the question is now read and shown on slide X itself.
8. **Spoken hook within 0.5 s.** S3's narration waited for the 1.4 s cold open; it now starts at 0.12 s, under the cold open.
9. **Sound design for peaks**: the bed sinks 14 dB over the 0.6 s before each impact (suck-out), then a sub hit; valleys sink 8 dB. Audio-only fixes are remuxed onto the existing picture (`-c:v copy`), no re-render.

## What did not move, and why

- **Code-only motion on stills plateaus around 6.5 to 7.5.** Every round's remaining majors were "one composition holds 5 to 8 s", "figures stand still on action lines". Gemini samples about 1 fps, so sub-second camera moves do not register; only real figure motion (generated clips) will. S2's clip prompts are in `art/recall-s2/reel/CLIP_PROMPTS.md` for the owner's yes.
- **Gemini is inconsistent across rounds** (the same loop dip was praised on S1 and called a blocker on S3; a stray text artifact it reported on S1 is not in the file). Treat single findings as leads, check them in the file, and change only what is confirmed.

## Process lessons

- Never run a stills check or a second render beside a full render: the 8 GB limit killed renders twice. One heavy job at a time.
- A `pgrep -f` waiter matches its own command line; wait on a PID instead.
- ChatGPT downloads: fetch the newest 1024x1536 image only after a score appears below the newest "ChatGPT said"; some replies write "9.2/10" without the word "score", and a verification crop can be the last image on the page.
- Deity figures: "a carved gold mask with calm closed features" produced a Buddha-like statue. Describe Nyame as an Akan goldwork mask, kente-banded robe and stool-throne.

## S4 to S7 reels, Dec 23, 2026 (template v3, `art/recall-reel-v3/`)
- Gemini on S4: v1 4.5 (opened on a calm road, 6 s shots, breezy bed, no foley, hard loop) -> v2 6.0. What moved it: a cold open on the payoff with its own spoken hook (the last slide, so the loop matches frame one), a new framing every two beats, the bed's top end rolled off, a drop to near-silence before the closing question, synthesised foley on the beats (dirt, splash, bubbles).
- Eased drifts don't read as cuts: v3 re-frames are hard (0.06 s), alternating wide and tight.
- Name cards collide with the line at y 1080: now y 880, gone 2.6 s into the slide.
- Free narration: Chatterbox clone from an 8 s reference of the series narrator. Check every line by speech-to-text and retake with new seeds; "pull", "figs" and "Anansi's" misread on first takes. Never run it beside a render (8 GB: the model was killed twice).
- Gemini hung or refused 4 times in a row the same evening (another session was reviewing on the same account); space reviews out.
- Invented in-between frames (ffmpeg minterpolate, mci) smear fast wings and limbs into ghosts: S7 IV's crow and S7 I's crows came out doubled when a 3 to 5 s free clip was stretched to 8 s (owner caught IV, Dec 27, 2026). The generated takes themselves were clean. process_clips.py now repeats real frames and caps the slow-down at 1.3x unless a pick asks for 'mci', kept for slow, smooth motion (a swim, a pour). Check every clip shot at full size on its fastest moving part, not only at contact-sheet size.
- A free take can stretch the wrong thing: S7 IV take 1 pulled the feather into a long ribbon from the spider to the crow's beak. Take 2 plucks one feather that drifts free.
- Check that the story beat happens, not only that the motion is clean: S7 v7's crow plucked the feather but let it drift away, while the line says the crows took their feathers back and flew home (owner, Dec 27, 2026). Neither free take carried it. Fixed in code without a new generation (`art/recall-reel-v3/pickups/s7_04_feather_in_beak.py`): erase the loose feather against a clean plate, draw the same feather hanging from hand-marked beak positions, and let bright wing pixels in front hide it.

## S7 v9 to v12, Dec 28, 2026 (Gemini 5.5, 7.5, 8.2)
- **Re-frames are not direction.** A cut every 1.3 s still read as static, then as "templated", because every chapter used the same punch-in. Each scene now has its own camera plan (`moves` in `reel_cfg.json`: start, end, from and to framing): a crane from the cracked earth to the tree, a fall with him into the river, a tilt from the pot down to the hole. Write the move from the line it serves. S4 to S6 still use the shared pattern.
- **A cut has to move the subject.** The hold check compares small thumbnails, so a zoom with the subject still centred counts as the same shot. Put him somewhere else in the frame.
- **Do not zoom a soft clip past about 1.5x.** At 1.8x the free clip's eight eyes smeared and Gemini counted six. Go back to the plate for close shots.
- **The loop:** the closing line clears first, then the picture dissolves into the opening shot and finishes a few frames early. The bed under it is the music that leads into frame one in the take.
- **Long lines shrink.** `recall_type.py` sets a line smaller when it is too wide; break it into three lines instead.
- **Clock changes:** Mar 14, 2027 is the day clocks change, so an 11:00 AM Central slot that day is -05:00.

## S7 v13, Dec 30, 2026 (Gemini round 4 on v12: 8.2)
- **Read every verb in the script against the picture.** Three times on S7 the voice named an action nobody did: the feather carried away, "he jumped off and ran", "Anansi jumped anyway". Before a review, list each verb and the second it happens on screen. No second, no line.
- **Show the thing the line names, alone.** "Had a hole in it" needs the hole, close, not a wide pour beside it.
- **A jump sells on what reacts:** the body sinks first, the branch bends and whips back, the feet trail. The plate was enough; no new clip was needed.
- **Water is not sparks.** Fine grey streaks with a few glints read as spray; round gold dots read as fire.
- **Loop:** hide only the opening line in the dissolve. Keep the header and the dark under it, or frame one jumps in brightness.

## S7 v14, Dec 31, 2026 (rounds 5 and 6: Gemini and Astra 6.3)
- **Do not show the trick before the line that reveals it.** The leaking pot was on screen while he was still proving himself. Hide the leak, let him drink, show who is judging him, then the hole.
- **A reaction shot is the best cut there is.** The crocodile's eye fixed a 4.47 s hold and carried the suspicion the voice never says.
- **Transitions can come from the story:** a crow's wing across the lens in the chapter where the crows lend feathers.
- **A dissolve between two shots of the same character doubles him.** Cut, or line the faces up first. Both reviewers saw two spiders.
- **More rounds did not raise the score.** Six rounds: 5.5, 7.5, 8.2, 8.2, 7.8, 7.5, each a fresh chat with new notes. Past round 3, act only on what both reviewers name or what comes back twice, and settle "is it better" with `review:compare` (rule 45).

## S7 v15, Dec 31, 2026 (owner: "the broken is not very clear")
- **Never put a low hit on a word.** It lands after the word. Measure the last word of every line that carries the moral: if its second half is more than about 6 dB under its first, re-read it.
- **Re-read the phrase, not the line.** A silence over 0.4 s before a phrase is a clean place to splice (`art/recall-reel-v3/retake_phrase.py`).
- **The plate is a puppet.** One limb cut out and hinged at the joint gives a real gesture for free. Pick the limb with empty ground around it: the short front leg vanished among the others, the tall one read at once.
- **Keep the body rigid and let the legs trail.** Warping the whole sprite stretched his abdomen into a drop.
- **Shadows on gold need a warm bias.** A neutral shadow turns the pale highlights grey-green.
- **Nobody stands on what he is denied.** The first crow perched on the figs it "ate nothing" of.
- **A held gesture still needs a cut.** The raised leg failed the stall check until the camera changed side.
- **A raised limb needs a bend and a lag** (v16). The joint leads, the tip follows a beat later, and it never locks straight.
- **A close shot keeps the face.** The v15 close-up followed the leg and cut off his eyes.
- **A showpiece wipe is used once per reel.**
