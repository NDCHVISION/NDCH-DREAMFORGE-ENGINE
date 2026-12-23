# Caption sync audit, 2026-12-22

Why: the Astra trial (`docs/ASTRA_REVIEW_TRIAL_KIT.md`, round 1) found that the posted 031 SAME IRON shows
its captions up to 2 s after the words are spoken. Gemini didn't catch it, and the release gate's
`caption-sync` check only looked for a pause inside one cue, so a cue that starts late passed.

## Method

`scripts/caption-sync-audit.py` transcribes each final file's audio with word timestamps
(faster-whisper, base.en), lines the caption words up against the spoken words, and measures how far
each cue starts from its first spoken word. Positive = the caption is late, negative = early. Limit:
0.3 s either way. On SAME IRON it matches the timings checked by hand on Dec 19 to within 0.1 s
("The hand that" spoken at 25.06 s; Astra said 25.1 s). Whisper word times can be off by about 0.1 to
0.2 s, so single cues just over the limit are borderline; the pattern below is not.

Files: each reel's `_FINAL.mp4` and its last caption file on the `express-NDCH_<engine>` release.
Engine 042 SOUNDING has no release yet. As the Astra trial showed for 023 and 025, a release file can
differ from the posted one; for 031 SAME IRON the posted version was checked and matches.

## Results (posted numbers)

| Reel | Status | Cues | Late > 0.3 s | Early > 0.3 s | Worst | Median offset |
|---|---|---|---|---|---|---|
| 031 SAME IRON | scheduled / live | 21 | 14 | 0 | 2.02 s late | +0.60 s |
| 032 FREE FALL | scheduled | 21 | 15 | 0 | 2.09 s late | +0.58 s |
| 033 HEARTWOOD | scheduled | 21 | 15 | 0 | 1.75 s late | +0.56 s |
| 034 ANECHOIC | draft | 23 | 16 | 0 | 1.91 s late | +0.71 s |
| 035 BACKWASH | draft | 21 | 16 | 0 | 2.48 s late | +0.59 s |
| 037 MAYBE | draft | 28 | 1 | 2 | 1.01 s late | -0.04 s |

- **031 to 035 all trail the voice.** Two thirds of the cues are late, by about 0.6 s on a typical cue and
  close to 2 s near the end. The lag grows through each reel. That points to the captions being timed on
  a voice track that was later changed (sped up or re-cut), but the cause hasn't been traced.
- **037 MAYBE (built after the Dec 20 pause-aware captions) is fixed apart from two cues:** "maybe." at
  6.78 s is up about 1 s before it is spoken (7.75 s; the voiceover's own pauses agree), and
  "The farmer's son" at 18.77 s comes about 1 s after it starts (17.76 s). Both pass the old check.

## What changed in the gate

`caption-sync` (`lib/release-gate.ts`, `cueStartProblems`) now also fails a reel when any cue starts more
than 0.3 s before or after its first spoken word, using the word timings the render already writes next
to the .srt. Renders without word timings still skip the check, as before.

## Fix order

1. **037 MAYBE (draft):** re-time cues 5 and 12, re-render, run the gate. It now fails the gate as is.
2. **034 ANECHOIC and 035 BACKWASH (drafts):** re-time every cue to its first spoken word before they are
   scheduled.
3. **031 to 033 (scheduled or live):** the owner decides whether to re-cut. A re-cut replaces the upload,
   so for live posts it costs their views and comments; the scheduled ones can be swapped before they go out.
