# NDCH 041 BACKWASH (posted 035): Suno prompt

The take used is the one the creator chose in Suno, **BACKWASH - The Force Comes Home**, added to
[`candidates/`](candidates/) as the only candidate. The render still scores it against the narration
to pick the best window; `music.json` and `chosen.mp3` record the result.

**Title**

```
BACKWASH - The Force Comes Home
```

**Style of Music** (given to Suno v6, 2026-12-08, no lyrics = instrumental; six takes made)

```
Dark psychedelic cinematic instrumental, 62 BPM, E Phrygian. Opens immediately on huge low frame drums hit like waves against stone, a long hiss of reversed cymbal after each, over a deep bowed-bass drone, no intro build. Around 0:06 a warped tape organ enters, slowly detuning and re-tuning, doubled by a ring-modulated echo that multiplies each phrase into overlapping copies. Around 0:15 the drums answer each other in two layers that collide off the beat. Around 0:25 everything drops to the drone and one sustained low organ note. Around 0:37 the drums return as one steady pulse, the echoes fall away, and the organ resolves to the root. Ends on the drone and one distant drum hit so it loops seamlessly. Heavy, hypnotic, grounded, restrained, ‑vocals, ‑choir, ‑humming, ‑piano, ‑guitar, ‑strings swell, ‑synth pads, ‑EDM, ‑trap, ‑lo-fi, ‑drum kit, ‑risers, ‑braams, ‑cheerful, ‑epic trailer
```

The exclusions went inline with a ‑ prefix (as on the creator's recent v6 songs), not in Exclude styles.

Why this bed: frame drums and a detuning organ echo the reel's two images, the wave hitting stone and
the echo that multiplies; the drop at 0:25 sits under the valley line "A crowd needs agreement to feel real."

Before this: four free ACE-Step beds (backwash_bed_{a,b}_take{1,2}) carried the first renders as stand-ins;
they were removed from candidates/ once the Suno take was chosen (still in git history).

**Window (2026-12-08):** the first render auto-picked 0:07-0:52, which only builds steadily. The song's one real
drop is at about 2:08 and its return at about 2:20, so `candidates/` now holds only 1:42.5-2:32.5 (starting on a
drum hit): the drop lands under the valley line (~0:25) and the return under "So hold" (~0:37). Lesson: when a
reel has a peak/valley map, map the song's loudness and pin the window to it; the scorer favours narration fit.
