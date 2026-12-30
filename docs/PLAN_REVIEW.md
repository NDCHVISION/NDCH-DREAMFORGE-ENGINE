# Plan review (DIRECTION.md rule 42)

Gemini reviews a reel twice before clips are made, then once finished. Changing a sentence is free. Changing a
finished clip is not.

| Step | Gemini sees | Catches | Cost to fix then |
| --- | --- | --- | --- |
| 1. Concept | The written plan | Weak hook, long holds, unclear story, shots AI video breaks | Nothing |
| 2. Board | Approved stills as a timed animatic | Weak frames, a person who changes between shots, dull order | A new still |
| 3. Finished file | The exact upload (rules 36, 37) | Glitches, sound, captions | A pickup or a re-render |

## Before the first round

Write these in the seed. `review:plan` will not run without them (engine 044 on):

```json
"viewer": {
  "feel":  "the one thing a stranger should feel, e.g. defiance",
  "want":  "what the figure on screen wants, in one line",
  "stake": "what they lose if they fail"
}
```

They are for us and the reviewer. They never go on screen or in a caption.

## Run it

```bash
npm run review:plan -- reels/express/drafts/NDCH_044_X.json --stage concept
npm run review:plan -- reels/express/drafts/NDCH_044_X.json --stage concept --round 2 --prev reviews/038_X/plan-concept-round-1.md
npm run review:plan -- reels/express/drafts/NDCH_044_X.json --stage board --audio voice.mp3
```

It prints the prompt. Paste it into the Gemini app on the Neon model; at the board stage attach the animatic it
writes to `output/`. Save the reply as `reviews/<SLUG>/plan-<stage>-round-<N>.md` with a triage table under it
(note, used or rejected, why). Then record the pass in the seed:

```json
"gemini_preflight": {
  "concept": { "score": 9.2, "round": 2, "open_blockers": 0, "plan_sha256": "<printed by review:plan>", "report": "reviews/038_X/plan-concept-round-2.md" },
  "board":   { "score": 9.0, "round": 1, "open_blockers": 0, "plan_sha256": "<printed by review:plan>", "report": "reviews/038_X/plan-board-round-1.md" }
}
```

`plan_sha256` ties the pass to the version Gemini read (idea, person, lines, pictures, timing, transitions,
directing, viewer, obstacle, turn moment, danger seen first). Change any of those later and the build stops: run the stage again, or, for a small fix Gemini
asked for, add `"changed_since": "what changed and why it is safe"` to that stage. It does not cover the still
images themselves, so a swapped still needs the board stage again.

The build refuses a reel from engine 044 on without both. If the owner lets one through, write why in
`gemini_preflight_waiver`.

## Reading the score

Scores wobble. 037 MAYBE got 8.5 and then 7.5 on the same day with only small changes between. Work from the
notes, not the decimal, and never flatten the idea to please the reviewer.

## If Gemini fails

Two failed tries, then the owner runs it: give him the plan and the finished prompt in one message (DIRECTION.md rule 36).
