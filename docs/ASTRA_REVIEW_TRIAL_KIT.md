# Astra review trial kit (Phase 0 of docs/ASTRA_PLAN.md)

Goal: find out whether GPT-6.3 Astra catches faults in NDCH reels that Gemini 4 Neon missed, using the exact
setup of the Gemini trial (`docs/GEMINI_REVIEW_TRIAL_2026-12-13.md`) so the two compare directly.
Cost: nothing beyond the ChatGPT plan. Time: about 15 minutes.

## Setup

1. **Get the 5 posted files.** Use YouTube Studio (Content > the video > ⋮ > Download), so Astra watches
   exactly what viewers saw. Release files that should match, if Studio is slower:
   - 023 AXIOM: `NDCH_029_AXIOM_FINAL.mp4` on release `express-NDCH_029_AXIOM`
   - 025 PARALLAX: `NDCH_031_PARALLAX_FINAL.mp4` on release `express-NDCH_031_PARALLAX`
   - 031 SAME IRON: `NDCH_037_SAME_IRON_FINAL.mp4` on release `express-NDCH_037_SAME_IRON`
   - 020 SECOND MOVE and 021 FAITH: Studio download (no single final file on a release).
2. **ChatGPT:** new chat, model **GPT-6.3 Astra**, thinking set to the highest level the plan offers.
   Use a normal chat, not the "NDCH Publication Quality Inspection" project (rule 40 is for non-video work,
   and its instructions would mix with this rubric).
3. **Keep it blind.** Don't mention views, Gemini, or which reels did well. Same order as below, one reel
   per message, all in one chat (as the Gemini trial did).

## Message 1 (paste as is, no file)

```
You are a senior short-form video editor. I will send five vertical NDCH reels, one per message. Each is meant to loop on Instagram Reels, TikTok and YouTube Shorts. For each one, watch the whole video and listen to the audio together, then grade it against this house standard. Report only what you can see or hear in that file, with timestamps (m:ss.s) precise to the moment it happens.

1. [hook] Frame one is already moving and is the most striking image in the piece, or its promise. No fade from black, no empty or abstract-only opening (gradient, fog, starfield with nothing acting in it). Something happens before 3 s the eye has not seen before. The hook line is on screen from frame one and the sung or spoken hook starts within 0.5 s.
2. [rhythm] Peak, mellow, peak: a hook peak (0-2 s), a breath, a second peak by about 8-12 s, a valley for the line that lands the meaning, a final peak, then the quiet end. While energy is high, a pattern break every 2-3 s (new scale, cut on a word, sound hit, speed ramp). Flag any stretch where one composition holds longer than its idea needs, or where motion stalls on a peak line.
3. [transitions] Every transition is motivated and moves the story forward. Flag jarring default cuts, dark-to-blinding-white flash cuts, jump cuts that read as mistakes, and repeated identical transitions.
4. [captions] On-screen text is readable on a phone at a glance: strong contrast against what is behind it, a consistent size, clear of the top bar and the bottom caption/button zone, on screen long enough to read, and timed to the words. Flag spelling errors, cut-off words, and any em dash in on-screen text.
5. [framing] Nothing that carries the piece leaves the frame by accident: heads, hands doing the action, the key object. Flag awkward crops and subjects drifting out of shot.
6. [presence] NDCH is grounded, strong and masculine. Figures move with purpose (walking, running, training, working). Flag any dancing, swaying, soft or posed movement, and any figure that just stands still while the piece needs energy.
7. [artifacts] Generation and render artifacts: morphing faces or hands, extra or melting fingers, objects that change shape between frames, limbs clipping through bodies or walls, pose pops, flicker, banding, compression blocks, frozen frames, black frames.
8. [audio] Clipping or distortion, dead air, music that drowns the voice or lyrics, flat dynamics where a peak should hit, sound hits that miss the cut they belong to, an abrupt cut-off at the end.
9. [ending] It ends shortly after the last spoken or sung line, with no long hold. Where there is an end title, it is clearly readable and fades cleanly at the very end.
10. [loop] The last frame flows into the first so the loop restarts cleanly, with no visible jump in picture or sound.
11. [story] A stranger who scrolls onto it gets the idea without context. The argument is shown, not only said: when a line names a mechanism, a shot makes it visible. It never reads as an announcement or the creator's personal story. The tone is dark, gritty and motivational, never bright or cheery.

Rules for your notes:
- Every finding names the exact moment, what is wrong, and one concrete fix an editor working in code (ffmpeg, Remotion, three.js) can make.
- Severity: "blocker" = would embarrass the brand or lose most viewers. "major" = clearly weaker than top accounts in the niche. "minor" = polish.
- Do not suggest dancing, a cheerful or bright tone, emoji, posting-schedule promises, or em dashes. Do not ask for a different concept: judge the execution of this one.
- Do not invent problems to fill a list. If a part works, say so in strengths. If you cannot judge something, say so instead of guessing.
- Score 0-10 against what top creators in this niche post today. 9+ means it holds its own next to them as is. Be strict.
- Also give a "swipe_away" estimate: the moment a cold viewer is most likely to leave, and why.
- First line of every answer: confirm whether you processed the audio track and roughly how many frames per second you sampled.

Answer each reel in this JSON shape only:
{"score": 0, "summary": "", "hook": {"verdict": "stops the scroll | weak | fails", "note": ""}, "swipe_away": {"at": "m:ss", "why": ""}, "findings": [{"start": "m:ss.s", "end": "m:ss.s", "area": "hook|rhythm|transitions|captions|framing|presence|artifacts|audio|ending|loop|story", "severity": "blocker|major|minor", "issue": "", "fix": ""}], "strengths": [""]}

Reply "ready" and wait for the first reel.
```

## Messages 2 to 6 (attach the file each time)

| Message | Attach | Text |
|---|---|---|
| 2 | 023 AXIOM | `Reel 1 of 5: "023 AXIOM".` |
| 3 | 020 SECOND MOVE | `Reel 2 of 5: "020 SECOND MOVE".` |
| 4 | 031 SAME IRON | `Reel 3 of 5: "031 SAME IRON".` |
| 5 | 021 FAITH | `Reel 4 of 5: "021 FAITH".` |
| 6 | 025 PARALLAX | `Reel 5 of 5: "025 PARALLAX".` |

When done, share the chat link (or paste the five JSON answers) to Claude. Claude saves them under
`reviews/astra-trial/` and fills in the tables below.

## Results, round 1 (2026-12-19, run by Claude in the owner's ChatGPT)

Chat: "Video Editing Review" in the owner's ChatGPT (GPT-6.3 Astra, thinking Max, about 5 min per reel).
Astra confirmed it processed the audio and sampled 2 to 4 fps, with 24 fps spot checks.

**Run as 3 of 5 reels.** 020 SECOND MOVE and 021 FAITH were downloaded from Studio to the owner's
Downloads folder but could not be uploaded from there (folder access declined); they are still to run.
Files were 720p copies compressed to fit the 3.8 MB upload limit, and Astra was told to ignore compression.

**File caveat found during the run:** the release files for 023 AXIOM and 025 PARALLAX are *not* the
posted versions. Their audio ends at 24.4 s and 15.7 s of 35 s (ffprobe), while the posted PARALLAX runs
36.0 s with sound throughout (checked in the YouTube player). Astra correctly reported the silent tails in
the files it saw, but those findings say nothing about the posted reels, so they are excluded below. The
posted SAME IRON matches its release file frame for frame at the checked moments (38.4 s, 42.6 s).

| Reel | Gemini score | Astra score | Gemini hook | Astra hook | Gemini swipe-away | Astra swipe-away |
|---|---|---|---|---|---|---|
| 023 AXIOM | 5 | 4 | fails | weak | 0:00-0:03 | 0:03 |
| 020 SECOND MOVE | 5 | not run | weak | | 0:03-0:05 | |
| 031 SAME IRON | 7 | 5.5 | stops the scroll | stops the scroll | 0:08-0:18 | 0:07 |
| 021 FAITH | 6 | not run | weak | | 0:00-0:02 | |
| 025 PARALLAX | 4 | 2.5 | fails | fails | 0:02-0:03 | 0:02 |

The two models agree on the ranking, the hook verdicts (2 of 3 exact, 1 adjacent) and where viewers leave.

| Reel | Both | Astra only, checked | Astra only, not yet checked | Already caught by rule 37 |
|---|---|---|---|---|
| 023 AXIOM | static opener; long holds; captions low in the UI zone | none | weight and wire leave frame 0:22.9-0:24.2; clicks 0:07.3; jarring room change 0:20.0; dark red emphasis hard to read | hold, stall |
| 031 SAME IRON | long portrait hold 0:08.3-0:17.8; hand artifacts | **REAL, blocker:** captions lag the voice by 1.2-2.1 s from about 0:25 ("You are the hand" spoken at about 38.0 s, captioned at 39.2 s; "So cast the key" spoken at about 41.7 s, captioned at 43.8 s; frames and SRT checked). **FALSE:** a 73 ms audio dropout at 0:45.5 (no timestamp gap, no level dip in the file) | fused fingers 0:30.0-0:34.6; mold shapes change at 0:18.2; "So cast the key" never shows the casting; 3.6 s music tail | hold |
| 025 PARALLAX | static opener; long holds; captions small and low | none | staircase revealed after the line that names it (0:05.9 vs about 0:23.7) | hook-text, hold, stall |

Gemini-only findings were not re-checked in this round (the Gemini trial recorded summaries, not every
finding), so the false-finding comparison is still open.

**Reading against the decision rule (provisional, 3 of 5):**
- Criterion 1 is met: the SAME IRON caption lag is real, published, missed by Gemini, and no rule 37
  check measures caption-to-voice sync.
- Criterion 2 (no more false findings than Gemini) can't be judged yet: 1 confirmed false for Astra,
  Gemini's not counted.
- To close the trial: run 020 and 021 (files are in the owner's Downloads), re-run 023 and 025 on the
  posted files (Studio download), then check the remaining "not yet checked" rows.

**Separate from the trial:** the caption lag is a pipeline fault, not only a SAME IRON fault. Cues drift
behind the voice in the second half, so later reels need checking, and a `caption-sync` check (SRT cue
starts against voice onsets, fail over 0.3 s) belongs in the rule 37 release gate.
**Done 2026-12-22:** the gate's `caption-sync` now fails any cue more than 0.3 s off its first spoken word, and
an audit found the same drift in posted 031 to 035; see `docs/CAPTION_SYNC_AUDIT_2026-12-22.md`.

## Decision rule (fixed before the results, so they can't bend it)

- **Astra earns Phase 1** if it has at least one real, Astra-only finding that would have changed a reel
  and isn't caught by rule 37, and it has no more false findings than Gemini.
- **Astra replaces Gemini** (and the Google AI Pro plan, $19.99/mo, renewing around 2027-02-13, can go) only
  if Gemini has no real, Gemini-only finding across the five reels.
- **Otherwise** Astra stays out of the pipeline; the result is recorded here and in `docs/ASTRA_PLAN.md`.
- Scores are recorded but decide nothing (the Gemini trial showed they don't predict views).
