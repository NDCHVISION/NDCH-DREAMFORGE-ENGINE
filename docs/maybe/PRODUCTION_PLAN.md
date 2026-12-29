# 037 MAYBE (engine NDCH_043): production plan

Seed: `reels/express/drafts/NDCH_043_MAYBE.json`. It is the first hamlet-shape reel (DIRECTION.md rule 39). The source is Sai Weng's horse from Huainanzi chapter 18, told straight (rule 38). **Status: the script is drafted and builds cleanly. Nothing has been generated.**

## How the script was made

1. Claude drafted it (2026-12-19).
2. The owner ran it through the Perplexity reel maker and Asta 6.3.
3. Claude tightened the result. The changes are listed in the seed's `amea_review.changes_from_the_perplexity_pass`.
4. Shortened the hook's first sentence to 6 words ("A farmer's only horse bolted north."). The build's opening rule allows 8 at most.

## Source check (Huainanzi 18, 人間訓)

An old man living near the frontier loses his horse to the Hu lands. The people console him, and he asks how they know it is not a blessing. Months later the horse returns leading a fine Hu horse. His son, who loves riding, falls and breaks his thigh. A year later the Hu invade and the able-bodied men take up bows. Of the men near the frontier, nine in ten die (死者十九). Because of his lameness the son survives, and father and son are both spared. The script keeps every one of these beats in order.

## Steps

- [x] Script and seed (the beat map reads as hamlet; rotation is open after 036 SOUNDING's man_in_hole)
- [x] Owner approves the script (2026-12-19)
- [x] Research and references (2026-12-19): `docs/maybe/REFERENCE.md`. Hexi Corridor oasis farm, Qilian peaks, a Han beacon tower, Western Han commoner dress, and Mongolian-type horses
- [x] Stills (2026-12-19), made in ChatGPT (NDCH _IMAGE_AESTHETIC, one chat): refs master, farmer, son and horses in `reels/express/stills/refs/NDCH_043_*`; clip stills 1 to 5 in `reels/express/stills/approved/NDCH_043_clip0*.jpg`; the clip 5 frame matches the hook for the loop. Plan for a Runway redo: `reels/express/stills/NDCH_043_MAYBE.json`
- [x] Edit-flow pass (2026-12-19, `.claude/skills/edit-flow`): each join's note names what carries the eye and the ear; clip 2 into 3 is now a hard cut on the guqin pluck (clip 2 has no downward motion for the old slide to follow); four `sound_events` (spanning trot, the scream leading the cut, the marching tramp, the dawn walk in the music's valley); motion prompts 1 to 4 updated; free-lane halves and the clip 4 retime are specified in the i2v file's `flow_pass`
- [ ] Motion prompts (`reels/express/i2v/NDCH_043_MAYBE.json`) approved by the owner
- [ ] Clips: Runway gen4.5 for 1 and 3 (about 180 credits), Wan free lane for 2, 4 and 5
- [ ] Suno takes from `suno_prompt` (guqin and xun, no erhu), then the cinetic take shootout
- [ ] Narration, express build, end card "DON'T NAME IT YET.", gemini-review, `release:gate`
- [ ] Post kit: caption, hashtags, location tag Jiayuguan Pass, first comment

## Progress

- 2026-12-19: owner OK'd generation. Free lane first, so the Runway preflight (production rule 1) only has to cover what Runway makes.
- Clip 4 (resolution): Wan take 1 (`free-ndch-043-maybe-clips`), cropped to 9:16, slowed 2.4x with motion interpolation to 24 fps (11.9 s for the 12 s slot), upscaled to 1080x1920. Smoke trails across the upper right as the dissolve needs; father and son turn their heads slightly, no drift. Preset `clip04.mp4`.
- Clip 5 (close): Wan take 1, slowed 1.6x the same way to 7.9 s for the 8 s slot; locked, the farmer and horse walk away up the road, the ridge and tower match the hook frame. Preset `clip05.mp4`.
- Clip 2 (build): not usable from the free lane after three tries. Take 1 turned "beacon tower" into a white lighthouse at 3 s (that wording is now out of the prompt); the camera-move retakes panned right and lost the farmer; the locked-camera retakes kept the frame but the dark horse backed out of frame left while the stallion trotted in place, so the "came back leading a stallion" beat breaks after 2 s. Takes on `free-ndch-043-maybe-clip02-r2` and `-r3`. Next: clip 2 on Runway (owner's call), then clips 1 and 3.
- 2026-12-20: Runway (run 50662185340, about 300 credits after the owner's top-up) made clips 1, 2 and 3; reviewed frame by frame from the stems (Express Stems run 50677790500).
  - Clip 1 (hook): kept. Gallop through the broken gate and up the road, the watchtower fixed upper right at the end for the dissolve. Note for the owner: the farmer turns and looks straight into the lens for about half a second near the start.
  - Clip 2 (build): Runway's take breaks at about 7 s (the camera trucks right, a large watchtower slides into frame and the stallion walks behind it). Trimmed to the clean first 6.8 s and slowed 1.47x with motion interpolation to 9.96 s, upscaled to 1080x1920: preset `clip02.mp4` (overrides the cached Runway clip).
  - Clip 3 (pivot): kept. The stallion rears, the son falls and lands in dust, the horse wheels away right, dust drifts right as the dissolve needs. No blood.
- Full render requested with voice_only=1 (never calls Runway; all five clips are cached or presets).


### 2026-12-20: first full render blocked by the loop seam check (run 50699397456)

- [x] Found the cause: the read at voice speed 0.82 ran 49.3 s against 45 s of picture, so the closing question was cut and the cuts landed about 4 s before their lines; no Suno track, so the end card faded the sound to silence; the last frame (dawn walk) did not match frame one (SSIM 0.43).
- [x] Timing fix: voice speed 0.9, the hook's first hold dropped, windows 0 / 7 / 16 / 23 / 35 (ends 1.5 s after the last word, about 43 s), sound events and the Suno prompt retimed.
- [x] Clip 1 preset: Runway take slowed 1.34x with motion interpolation (6.7 s). Clip 5 preset: the walk dissolves on a warm light bloom into the hook's first frame and holds it (last frame vs frame one SSIM 0.998).
- [x] Music bed (free ACE-Step, PR #581) instead of Suno: make takes from the retimed `suno_prompt`, add them to `reels/express/music/NDCH_043_MAYBE/candidates/`.
- [ ] Full render (voice_only=1), then the checks: cuts against lines, LUFS, caption readability, loop, Gemini review.

### 2026-12-20: render 2 (run 50704055790)

- [x] Free ACE-Step bed (engine picked b_take1 against the real cut): sound seam passes, loudness -14.2 LUFS.
- [x] Picture seam 0.42: the end card's 103% push on the held frame. End card now settles back to 100% (seam 0.92 locally).
- [x] Windows moved to the measured read (0 / 8 / 18 / 25 / 36), tail 2.5 s, clip 1 and clip 5 presets remade.
- [ ] Render 3, then the checks and the Gemini review.

### 2026-12-20: render 3 (run 50707393277)

- [x] Loop seam passed (picture 0.91, sound clean), loudness -14.3 LUFS, music b_take2.
- [x] Release gate (rule 37) blocked holds over 4 s in clips 2, 4, 5 and stalls at 36-40 s and 44-46 s: presets re-cut with punch-ins; the close pulls back onto frame one instead of freezing.
- [x] Render 4 (run 50709366215): seam 0.93; gate still read clip 2 as one framing and clip 4 faces as a stall. Re-cut, checked with the gate measures.
- [ ] Render 5, then the checks and the Gemini review.

### 2026-12-20: render 5 stopped (ElevenLabs quota spent, resets Dec 28)

- [x] Free voice: Chatterbox on the free lane, per sentence, calm setting chosen by the owner; assembled with word timings (scripts/assemble-free-voice.py). Engine reads seed `voice.file` / `voice.timings` instead of calling ElevenLabs.
- [x] Sound effects parked (`sound_events_parked`): no free source works tonight.
- [ ] Render 6, then the checks and the Gemini review. Restore the sound effects when possible.

### 2026-12-20: render 6 (run 50721096288)

- [x] Free narration from file, no ElevenLabs; loop seam 0.91; master -14.6 LUFS, -1.6 dBTP; hold and stall pass.
- [x] Voice-gap (two silences over 1.5 s): holds parked, first cut at 7 s, clip 2 slowed to fill its slot.
- [ ] Render 7, then the checks and the Gemini review.

### 2026-12-20: owner watched render 7

- [x] Extra limbs in the fall: clip 3 preset starts 1.6 s in, past the tumble.
- [x] "Maybe" missing: assemble-free-voice.py resample bug cut sentence ends; fixed and re-assembled, verified word for word.
- [x] Gemini review: new push trigger (reels/express/gemini-request.txt); round 1 on render 7 runs on merge.
- [x] Render 8 (run 50727126122): all checks pass but stall at 41-43 s (close froze early). Clip 5 re-timed.
- [x] Gemini review run: trigger works, but the repo has no GEMINI_API_KEY secret; reviews go through the Gemini app until one is added.
- [x] Render 9 (run 50730600278): every gate passes, all words spoken; last word cut to "law" by the engine tail trim. Fixed in assemble-free-voice.py.
- [ ] Render 10, then the Gemini review.

## Render 11 (2026-12-21): Gemini review fixes

Gemini (Roman account) scored render 10 at 6.2/10. Each finding was checked against the frames and the mixed audio before acting.

- [x] 34-40 s: son walked with no limp under "his broken leg, stayed home". Clip 5 rebuilt from free Wan 2.2 takes (release `free-maybe-stayed-home`, stills from clip 4): the army leaves while father and son sit at the wall, splint in view; push on the son; the same light-bloom into frame one.
- [x] "maybe" on screen 1.8 s before it is spoken. Engine: a held pause (0.6 s+) starts a new cue; long lines prefer to break on commas; release gate `caption-sync` check (needs the word timings the render now writes next to the .srt).
- [x] Fall cut landed mid "maybe": boundary 17 -> 18.
- [x] Faint spaced "MAYBE" under the end card: the end title rule doubled the card. From engine 043 an end card replaces it.
- Not acted on: "What are you" missing (it is on screen at 40.6 s, word at 40.7 s); closing shot mismatch (the last frame is frame one).
- [x] Render 11 (run 50750480039): release gate PASS incl. caption-sync, loop seam 0.92, -14.2 LUFS / -1.7 dBTP.

## Render 12 (2026-12-21): hip twist in the fall

- [x] Owner spotted the son's hips turning 360 degrees as he falls (20.3-20.9 s). Clip 3 re-cut: wide to 2.3 s, then the legs close-up. No generation.
- [x] Render 12: the hips still rolled (owner). Trimming can't fix the Runway take.

## Render 13 (2026-12-21): fall rebuilt

- [x] Owner-approved Wan prompts (free). Only wide take 1's first 1.4 s held up. Clip 3: stallion crop / clean fall / held legs frame, so his body never moves on screen.
- [x] Render 13: every frame 18-23 s checked, body holds its shape; two-frame flash at 20.5 s found and removed.
- [ ] Render 14 and a re-check.

## Render 15 (2026-12-22): the arm and the horses

- [x] Owner: the son's arm still looks broken in the fall; the horses should jog toward the farmer, not past him.
- [x] Clip 3: stallion rearing over his thrown leg, then his legs under the hooves. No arm in frame at any point. Cut lands on "fell".
- [x] Clip 2: the sideways walk is out; both horses come head-on under "The farmer said: maybe."
- [x] Proof cut checked: release gate PASS, loop seam 0.92, -14.2 LUFS / -1.7 dBTP. Gemini (Roman account, Neon) 7.2/10.
- Gemini findings not acted on: "horse clips through the gate" at 1-2 s (misread: it runs behind the smashed gate, checked frame by frame). Left for the owner, since they change approved scenes: the army is on screen before "But war came"; the dissolve at 23 s; the son's sandal in the air against the wrapped foot on the ground.
- [x] Render 15 matches the proof cut (2026-12-22, run 50988579182): largest frame difference 2.5 of 255, release gate PASS.

## Render 16 (2026-12-22): real sound and a living ending

- [x] Owner: "see if we have any other tools to play with to maximize then lets send her out."
- [x] Sound: real recordings for the bolt, the two horses, the neigh and fall, the march and the torches (`reels/express/sfx/NDCH_043_MAYBE/README.md`). Every word still transcribes.
- [x] Ending: the freeze is gone. The opening shot plays backward in slow motion, so the farmer looks at the viewer on "What are you still calling a loss" and turns back to the horse on the reel's first frame.
- [x] Gemini (Roman account, Neon): first mix 6.5, FIX FIRST (march too heavy, ending read as frozen). After the fixes 8.5, PUBLISH, no blockers; the march then came down another 2.5 dB on its note.
- [x] Owner: the sandal in the fall shows. It was in frame from 18.0 to 20.5 s, under narration, so the shot is reframed, not trimmed: the crop rides just above the sandal and eases out as it leaves. Only the wrapped foot on the ground is seen now.
- Left as is: "loss..." with an ellipsis (approved wording).
- [x] Render 16 matches the proof cut (2026-12-22, run 51159296449): all 1,127 frames within 2.2 of 255, audio match 0.9996, release gate PASS, -14.1 LUFS, -1.7 dBTP.

## Render 17 (2026-12-22): caption timing

- [x] Captions re-timed to the heard voice (`words.json`, PR #618; `docs/CAPTION_SYNC_AUDIT_2026-12-22.md`). Render 17 (run 51217391129, voice_only, presets only, no Runway): release gate PASS incl. the new cue-start `caption-sync`, loop seam 0.91, -14.1 LUFS, -1.4 dBTP, end card added.
- [x] Gemini (Roman account, Neon, 720p review copy, sampled about 1 fps): 8/10, hook "stops the scroll", swipe-away 0:12. Triage against the frames:
  - 0:11.0-0:14.9 rhythm, major: **real.** From 12.5 to 14.9 s the shot holds on the back of the farmer's head with the horses out of frame while "stallion from the steppe. The village said: good luck." is spoken (gate: longest hold 3.96 s of 4.00). Fix would move the ridge two-horse shot earlier or cut to the stallion on "stallion"; it changes an approved scene, so it is the owner's call.
  - 0:45.5-0:46.9 loop, major: **rejected, not in the file.** The last frame is the bright opening composition (horse in the dust, farmer left, no vignette, no title); the end card has faded by 46.0 s and the loop seam measured 0.91. Gemini's 1 fps sampling missed the fade.
  - 0:43.0-0:46.9 ending, minor: **rejected, hub design.** The 2 s end card (`lib/end-card.ts`) follows the reel's planned tail.

## Render 18 (2026-12-22): show the stallion when it is named

- [x] Owner: go. Clip 2's three shots re-ordered in the preset (no new footage): the wide shot runs to "stallion" (11.4 s), the two horses close up carry "stallion from the steppe. The village said: good luck.", and the farmer's back takes "The farmer said: maybe." into the hard cut at 18 s, as the clip_transitions note already describes. Farmer shot slowed 3.5% to fill the slot. The trot under clip 2 is one continuous sound event, so it is untouched.
- [x] Render 18 (voice_only, presets only): express run 51243913223 FAILED the release gate on one check, hold. The stallion now shows when named (checked on frames at 11.5 to 13.5 s) and caption-sync, hook, voice gap, copy and stall all passed, but the wide shot over the wall and the horses close up share the same light layout (bright sky over dark ground), so the gate read them as one composition held 6.29 s (8.13 to 14.42 s, max 4.0). Not released.

## Render 19 (2026-12-22): break the 6.3 s hold

- [x] Clip 2 re-cut again from the same three shots, no new footage: wide 1.6 s, farmer's back 2.0 s, the two horses 3.4 s (on screen from about 11.5 s, so still under "stallion from the steppe"), farmer's back 1.6 s, then the rest of the wide (the farmer in frame with both horses) under "The farmer said: maybe." The farmer cuts are what reset the gate's composition clock. Measured with the gate's own `measureCompositions` on clip 1 + clip 2 + clip 3: longest 3.42 s. A punch-in on the horses (1.35x and 1.6x) was tried first and did not break the composition.
- [x] Render 19 (2026-12-23): express run 51278143380 on main after #635. Release gate PASS on all six checks (hold: 34 compositions, longest 3.96 s; caption-sync PASS), loop seam PASS (SSIM 0.91), master 1080x1920, 11.7 Mbps, -14.1 LUFS, -1.4 dBTP. Frames checked: horses under "stallion from the steppe" (12 to 13.5 s), the farmer's back under "The farmer said:", and the wide with the farmer and both horses under "maybe."
- [x] Gemini r19 (Neon, Roman account, 720p review copy, chat "Reel Quality Review"): **7/10**. The r17 stallion finding is gone. Triage against frames:
  - 0:01.0 to 0:01.8, blocker, artifacts: **real.** In clip 1 the bolting horse dissolves into the gate slats instead of clearing them (checked at 12 fps). It was in every earlier render; r17 missed it. Fix: trim the morph and cut from the horse mid-leap to the road wide, or regenerate the fence exit (paid, needs the owner's yes with the prompt shown).
  - 0:03.0 to 0:07.5, major, rhythm: **partly real.** One moving road shot carries both "bad luck" and "The farmer said: maybe." The gate passes it (the camera move splits it at 3.6 s), but a cut to the farmer on "The farmer said:" would mirror the clip 2 pattern.
  - 0:23.0, minor, transitions: **real.** The cross-dissolve from the stallion's legs to the torch march reads as a muddy double exposure. Fix: hard cut on the hoof impact.
  - 0:23.5 to 0:40.5, major, rhythm: **partly real, overstated.** The march cutaways at about 31 to 33 s are there, but the seated pair repeats in near-identical angles; a slow push-in from 37 s would carry the closing lines.
  - 0:37.0, minor, presence: **rejected.** The son is seated because his leg is broken; that is the story.

## Render 20 (2026-12-23): free pickups from Gemini r19

- [x] Clip 1: the horse melting into the gate slats (clip frames 30 to 59) is now a 6-frame whip: the 30 frames run at 5x with a 5-frame motion blend, so the gate pass reads as a speed ramp and the morph is not readable. The road that follows runs at 0.83x (frame blend) to keep the clip at 180 frames. Checked on stills; the gate's composition measure on the new clip: longest 3.13 s.
- [x] Shot 3 into shot 4: the 0.6 s dissolve is now a hard cut on the hoof impact (`clip_transitions` after clip 3). Length is unchanged: blends borrow from both sides of the boundary.
- [x] Clip 5: slow push-in on the seated pair, 1.00 to 1.10 eased over clip frames 80 to 166, easing back to 1.00 through the dissolve into the opening shot so the loop frame is untouched.
- Left as is: the road shot over "bad luck" and "The farmer said: maybe." (0:03 to 0:07.5). The gate passes it and the camera move carries it; a farmer insert would need footage that is not in clip 1.
- [x] Render 20 (2026-12-23): express run 51448565874 on main after #643. Release gate PASS on all six checks (hold: 28 compositions, longest 3.71 s; caption-sync PASS), loop seam PASS (SSIM 0.87), master 1080p 11.7 Mbps. Frames checked: the whip over the gate at 0:01 (no morph readable), the hard cut at 0:23, the push-in from 0:37.
- [x] Gemini r20 (Neon, Roman account, chat "Reel Review Report", 2026-12-24 UTC; two earlier attempts errored): **8/10** (r19 was 7). The gate morph and the 0:23 dissolve are no longer flagged; hook rated strong. Triage against frames:
  - 0:02 to 0:07.5, major, rhythm: **partly real, same as r19.** One road shot over two lines; the gate passes it. A punch-in split at about 0:04.5 is a free option for render 21.
  - 0:23.0, minor, captions: **real, small.** "and broke his leg." stays up about 0.25 s past the hard cut into the night march.
  - 0:30 to 0:33, minor, framing: **rejected.** Frames show the son framed bottom left with the column behind; no stray sliver of the farmer.
  - 0:37 to 0:40.8, major, rhythm: **already addressed.** The push-in it asks for is in render 20 (1.00 to 1.10); Gemini did not register it, so a stronger push (to 1.15) is the free option if wanted.
  - 0:40.7, minor, captions: **partly real.** "What are you" shows about 0.4 s before "still calling a loss..."; caption-sync passes because it follows the words.
  - 0:41.2, minor, framing: **rejected.** That is the opening composition coming back for the loop; the farmer's face is fully in frame.
  - 0:46.8, major, loop: **rejected.** The last frame and frame 0 show the same horse pose (checked side by side); the seam check passed.
  - 0:46.8, minor, audio: **rejected.** The seamless loop mode has no fade-out by design; the seam check measured the bed level across the join.
- Verdict: releasable at 8/10. Optional render 21 (free): punch-in split on the road shot, stronger close push-in, trim the 0:23 caption tail.

## Cover and post kit (2026-12-22)

- [x] Cover `assets/covers/037_MAYBE_vertical.png` (Architecture V2.0). One horseshoe on one nail, hung sideways: neither up (luck kept) nor down (luck lost), half in dawn, half in storm. Drawn in ChatGPT, project NDCH COVERS, chat "Create MAYBE Cover". Graded 9.4 there; its one score under 8.5 was the approximated emblem (8.4), so the drawn stamp was replaced with the official mark. Geometry check PASS.
- The assembler flags a 4.8% stretch. That is a correction, not a distortion: ChatGPT returned the 9:16 cover at 916x1717, too narrow, and the template restores it.
- [x] Post kit `posts/reels/037_MAYBE.json`, all five platforms. Location: Vasa Museum, the ship that survives because she sank.
- [ ] Schedule after 036 SOUNDING. Slots held 2026-12-22: YouTube, Instagram and TikTok Fri Jan 8, LinkedIn Feb 2, Facebook Feb 11.

## Render 21 (2026-12-24): push for a 9

The owner asked for it as good as it can be, so render 21 takes the free fixes from Gemini r20.

- [x] Clip 1: hard punch-in to 1.25 on the horse at 0:05.2, the moment "The farmer said:" starts, drifting to 1.32 into the dissolve. That splits the 0:02 to 0:07.5 road shot on a line change. Gate composition measure on the new clip: longest 2.21 s.
- [x] Clip 5: the close push-in is stronger (1.00 to 1.15, was 1.10), so the move reads; it still eases back to 1.00 before the loop frame.
- Kept: "and broke his leg." finishing about 0.3 s over the hard cut into the march. The cut lands on the hoof impact and the word finishes over it (a J-cut); moving the cut past the word would need clip 3 to run longer than its 5.375 s preset, and the caption follows the voice by rule.
- Kept: "What are you" at about 0.35 s. It is the voice's own phrasing and caption-sync passes; merging the cues would break the word timing law.
- [x] Render 21 (2026-12-25): express run 51702041673. Release gate PASS on all six checks (longest hold 3.71 s, caption-sync PASS), loop seam PASS (SSIM 0.91, best yet). Frames confirm the punch-in at 0:05.2 and the 1.15 push-in from 0:37.
- [x] Gemini r21 (Neon, Roman account, chat "Reel Review Error", run twice in one chat): **7.8 and 7.6** (r20: 8). Within Gemini's run-to-run spread; two of its three majors are wrong on the frames:
  - 0:02 to 0:07.5 "no cut or framing change": **rejected.** The 1.25 punch-in at 0:05.2 is on the frames; Gemini samples about 1 frame a second and missed it.
  - 0:46.9 loop "brightness pop": **rejected.** The end card darkens before the last frame; the last frame is the bright opening shot (checked side by side) and the seam check passed at 0.91.
  - 0:17 "maybe." missing: **rejected.** The caption is on screen from 0:17.46.
  - 0:23 the war march arrives before "But war came" (0:25.7): **real, new.** Fixing it means moving the shot 3/4 boundary to about 25.6 s, which needs clip 3 slowed to about 0.7x and re-anchored narration; a structural change, not a pickup.
  - Caption tails over cuts and the low-mid music under the voice at 0:24 to 0:35: minor, noted.
- Verdict: render 21 is the best cut so far on the measurable checks. Releasable; the war-beat move is the one change left that could lift it.

## Render 22 (2026-12-25): the war arrives on its line

The owner's goal is the best version, so render 22 takes the one real structural note from Gemini r21: the torch march came in at 23 s, about 2.7 s before "But war came", giving the next beat away.

- [x] Shot 3/4 boundary moved from 23 to 26 s (boundaries are whole seconds), so the march cuts in as the resolution line starts; the narration is anchored, so "But war came" now begins on the cut.
- [x] Shot 3 (the stallion's fall) is used whole and slowed to fill its 8 s slot (`clip_source_seconds` 3: [0, 5.375], about 1.49x slow motion, under the 2.5x limit). "Bad luck. Maybe." now plays over the fall, not the army. Composition measure on the slowed clip: longest 2.2 s.
- [x] Shot 4 re-cut from its own footage to fit the shorter 8 s slot and follow the lines: the torch column wide (2.6 s) under "But war came", the son watching the march go (3.5 s) under "sent to fight, and nine in ten never came back", then the farmer and son on the step under "The farmer's son, with his broken leg". Composition measure: longest 3.17 s.
- [x] The march and torch sound beds start at 26 s, shortened by 3 s so they still end where they did.
- [x] Render 22 (2026-12-25): express run 51719044536. Release gate PASS (longest hold 3.42 s, voice-gap 1.46 s, caption-sync PASS), loop seam SSIM 0.91. Frames confirm the war march now cuts in on "But war came" (26.2 s) and "Bad luck. Maybe." plays over the slow-motion fall. Found on frames before Gemini: a 0.33 s flash of the seated pair at about 28.6 s, because shot 4's second piece started at 7.0 s, just before the source's own cut at 7.375 s.

## Render 23 (2026-12-25): remove the flash frame

- [x] Shot 4's son-and-march piece now starts at 7.42 s in the source, after its cut, so the flash of the pair is gone. Composition measure: 2.63, 3.5 and 2.5 s.
- [x] Render 23 (2026-12-26): express run 51880111848. Release gate PASS (longest hold 3.50 s, voice-gap 1.46 s, caption-sync PASS), loop seam SSIM 0.91. Frames confirm the flash at 28.6 s is gone. Superseded by version 24 (ear fix on these frames).

## Version 24 (2026-12-27): the stallion has two ears

- [x] Third ear on the rearing stallion, 0:19.7 to 0:22.3, removed in code on the finished frames (`reels/express/recuts/037_MAYBE/`). Release gate PASS.
- [x] Own frame check of version 24 at 6 fps (2026-12-28): two ears, four legs, end card reads 037; release gate PASS on a rebuild from the scripts.
- [x] Gemini on version 24 (2026-12-29 UTC, Neon, Roman account, chat "Reel Review Error"; first reply errored, the retry in the same chat answered). Rebuilt here from render 23 with `ear_fix.py` and `splice.py`, 720p review copy. **8/10.** The war-beat note from r21 is gone and no artifact (ear, limbs, clipping) is flagged. Triage against frames:
  - 0:02 to 0:07.5 road shot "no pattern break": **rejected**, the punch-in at 0:05.2 is on the frames (Gemini has missed it three times).
  - 0:08 the cut to the returning horses lands while "maybe." is still on screen: **real, minor.** The boundary sits at 8 s and "maybe." ends at about 8.3 s.
  - 0:24 "Bad luck." missing: **rejected**, cue on screen 23.56 to 24.44 s.
  - 0:41 farmer cropped at the left: **rejected**, the opening composition returning for the loop.
  - 0:46.5 end-card scrim brightness pop: **rejected**, the last frame is the bright opening shot and the seam check passes at 0.91.
- Verdict: version 24 is the cut to post (best fixes, no flagged artifacts, 8/10).
