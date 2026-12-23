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
