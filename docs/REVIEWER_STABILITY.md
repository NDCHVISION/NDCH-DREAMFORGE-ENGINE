# Can we trust the reviewers' marks? (DIRECTION.md rule 45)

The owner's question, 2026-12-30: does it stabilize, and is ChatGPT Astra 6.3 any steadier now that it watches video?
Raw runs: `reviews/order-test/log.json`. Work out any log with `npm run review:compare`.

## Test 1, 2026-12-30: THE MARGIN, old cut against new cut

Same two 576 px files every time, neutral names, a fresh chat for each run. The two cuts share the walk and the sewing
frame for frame; they differ in the opening's clean-up, the last ten seconds, and the sound under them.

| Reviewer and wording | Old first | New first | Winner both ways? | One file moved by |
| --- | --- | --- | --- | --- |
| Gemini 4 Neon, early wording | old 7.2, new 7.5 | new 7.9, old 8.3 | **no**, second one won | 1.1 |
| Gemini 4 Neon, standard wording | old 6.5, new 7.5 | new 7.5, old 6.5 | yes, new by 1.0 | 0.0 |
| Astra 6.3 Medium, standard wording | old 7.8, new 8.2; old 7.2, new 7.9 | new 8.3, old 7.9 | yes, new by about 0.5 | 0.7 |

What it shows:

- **The wording did more than the model.** Making the reviewer state the sound and the frame rate first, and letting it
  call a tie, went with a steady answer from both. One pair each on Gemini, so this is a good sign, not yet proof.
- **Astra is usable for video.** It confirmed the sound and 1 to 2 fps with closer checks, took about two and a half
  minutes, and correctly said the walk and the sewing were identical in both cuts in all three runs.
- **Both gave the same reasons:** the new ending lands on the first frame, the old one dissolves between two different
  pictures; the footsteps under the last walk ground it. Both are true in the frames.
- **Single marks still wander.** Astra's mark for the same old cut ran from 7.2 to 7.9. The lead was steadier than the marks.

Not tested: whether either mark predicts views (the Gemini trial of Dec 13 found it did not), Astra at a higher
thinking level, and Astra with the early wording.

## Next tests

Run the same two files again, both orders, with both reviewers:

- [ ] about 2027-01-20
- [ ] when Gemini or Astra changes version
- [ ] once a quarter after that

Three in a row where the order changes nothing, and the owner can drop the swap for that reviewer.
