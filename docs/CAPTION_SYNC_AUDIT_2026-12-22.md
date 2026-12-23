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

## Cause and fixes (2026-12-22, same day)

**031 to 035: voice holds never reached the published audio.** `applyVoiceHolds` wrote the held voice to
`voiceover-held-N.wav` and gave the captions the held timings, but the music mix
(`scripts/analyze-reel-music.ts`) reads `/tmp/voiceover.mp3` and `/tmp/voiceover_clean.mp3`, which still held
the voice without its pauses. Every reel with `voice_holds` and a music mix (engine 037 to 042) published
captions that fall behind at each hold. Fix: `writeHeldVoiceBack` in `generate-reel.ts` writes the held
voice to both files; test in `voice-holds.test.ts`.

**037 MAYBE: free-voice timings spread by length.** `scripts/assemble-free-voice.py` spread a sentence's
words by character length whenever the recogniser heard a different word count, which put "maybe." about
1 s early. Fix: `align_spans` lines the script's words up with the heard words and pairs unmatched ones;
`--retime` re-times an existing `words.json`. 037 MAYBE's `words.json` is re-timed (5 words moved
0.4 to 1.1 s) and `render-request.txt` asks for render 17 with `voice_only=1` (all 5 clips are presets, so
no Runway).

**034 ANECHOIC and 035 BACKWASH (drafts): audio rebuilt, picture untouched.** Their Runway clips are no
longer cached, so a re-render would pay for new clips. Instead the published audio was rebuilt: the
original audio up to the first hold (opening sound event kept), then the clean narration with its holds
over the same music (offset 0, matched in the final's own tail), the engine's ducking, levels matched on
the stretch before the first hold, crossfaded back into the original once the voice ends (end-card bed
kept), mastered with `scripts/master-final.sh`. Audit with the small.en model:

| Reel | Late before | Late after | Worst after | Master |
|---|---|---|---|---|
| 034 ANECHOIC | 16 of 23 (1.89 s) | 2 (0.32 s, 0.45 s) | 0.45 s | -14.2 LUFS, -1.3 dBTP |
| 035 BACKWASH | 14 of 21 (2.34 s) | 2 (0.46 s, 0.74 s) | 0.74 s | -14.2 LUFS, -1.3 dBTP |

The cues still over 0.3 s are placed late in the burned-in captions themselves; only a re-render moves
them. The rebuilt files were sent to the owner; this session cannot upload release assets, so they still
have to replace `NDCH_040_ANECHOIC_FINAL.mp4` and `NDCH_041_BACKWASH_FINAL.mp4` on their releases (keep
the old ones as `_before_capsync`). Both need a listen at the splice (034: about 12.6 s, 035: about 13.3 s)
and the rule 36 review before they are scheduled.

**031 to 033:** not touched. Same rebuild works for 032 and 033 before they go out, if the owner wants it.
