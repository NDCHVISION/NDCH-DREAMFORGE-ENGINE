# 026 to 029, edition II: recut from their own footage (Jan 1, 2027)

Owner, Jan 1: recut the older weak reels from the footage they already have, in the newer style, rather than writing new stories. Nothing was generated and nothing was spent. **None of these is posted or scheduled; each needs the owner's yes.**

All four: 1080x1920, 30 fps, 13 Mbps, -14 LUFS (within 0.4), true peak under -1.5 dBTP, no more than two brightness jumps in any second.

| Reel | Old | New | The one directing idea | Astra 6.3, old then new | Gemini Neon, new first |
| --- | --- | --- | --- | --- | --- |
| 028 RUN | 35 s | 20 s | Stop and go: the real engine runs on the song's beat; when the copy is on screen everything stops dead | 6.2 to **8.5** | 4.5 to **6.5** |
| 027 BEARING | 35 s | 23 s | The chain puts itself back together in frame one, then breaks for good on "breaks a pattern" | 6.6 to **8.1** | 5.8 to **7.2** |
| 029 PRESENCE | 45 s | 28 s | Her living face cut against the same face as a shell; the sound goes hollow whenever the shell is on screen | 5.8 to **8.2** | 3.0 to **7.0** |
| 026 INVENTORY | 30 s | 21 s | The light dies first, then each thing is found in the dark with its own small sound | 5.1 to **8.0** | 1.5 to **6.5** |

How to read the scores: each was a fresh chat. Astra saw the old cut first, Gemini saw the new cut first, so the new cut won from both positions. They are not one file scored twice: notes were applied between and after the two reviews, and the last small fixes were not scored again. Astra's INVENTORY score is for a first version on an older draft of the narration.

The release gate passes on 026, 027 and 029. On 028 it reports one line, "Not the work that keeps it turning": that is the reel's original spoken line and is meant literally, so the caption matches the voice.

## Worth keeping

- **Check the narration against the published file, not the file name.** INVENTORY's `_voiceover.mp3` on the release is an older draft. The published words ("The cup. Someone kept it warm.") are better.
- **Voice only inside the finished mix?** `sep.py` (Demucs) took PRESENCE and INVENTORY down to near silence between lines. Subtracting the known song failed: the mix used another take.
- **Spend the big event once.** BEARING's first recut replayed the chain break three times and it lost its force.
- **Work the stills.** They are 1088x1920 where the clips are 720x1280, so close-ups come from the stills and movement from the clips.
- A glow outline reads as a filter. A plain silhouette does the same job.
- Keep the caption shading neutral on skin: the warm scrim in `lib.py` left a grey smear on faces.

Shared code: `lib.py` (picture), `snd.py` (voice, music, mastering, captions), `srt.py`, `flash.py`, `sep.py`. Each reel's folder holds `tl.py` (times), `cut.py`, `mix.py`. Paths point at the machine they ran on.

Covers: `assets/covers/0NN_II_*_vertical.png`, with the R in `assets/covers/re-release/` (built by `edition_ii.py`).

## What takes each to a 9: one new shot

Both reviewers, asked separately, want the same thing: a human hand doing something. Not generated; these wait for the owner's yes.

1. **028 RUN**, under "Build the next one": *Extreme close-up, one continuous shot, dark workshop, single hard warm light from the left. The scarred, oil-stained hands of a dark-skinned man in his sixties press a steel crank pin into the hub of a black iron flywheel, then pull the rim down in one firm turn. The wheel spins and keeps spinning as his hands leave frame. A dull brown clay copy of the same wheel sits out of focus behind, not moving. Real skin, grease, metal dust in the light. No face, no text, no logos. Slow push in.*
2. **027 BEARING**, under "You do": *Overhead close-up, one continuous shot, dark slate table split by a deep black crack, warm lantern light from the top of frame. A dark-skinned man's hand closes around a scratched round gold medallion on a heavy gold chain, pulls it up out of the crack and lays the chain across the stone toward the light. The hand lets go and the chain settles. The crack stays. Links keep their shape and weight. No face, no text. Camera still.*
3. **029 PRESENCE**, under "and who they are when no one is watching": *Medium close-up, one continuous shot, a brown-skinned woman in her twenties, dark curls pinned up, charcoal sweater, alone in a dark kitchen at night lit by one harsh light overhead. She holds a polite smile toward someone leaving off screen. The light from the closing door slides off her face. The smile goes, her jaw sets, her eyes drop. Real skin texture, no make-up shine. No tears, no text. Camera still.*
4. **026 INVENTORY**, under "Someone kept it warm": *Close-up, one continuous shot, near-black stone room, one low amber light from the right. An older dark-skinned hand sets a steaming black clay cup down beside a wooden chair and withdraws into the dark. A moment later a younger hand comes in from the other side and closes around the cup. Rising steam, real skin, dust in the light. No faces, no text. Camera still.*

025 PARALLAX was looked at and left: five near-identical dark shots and no people. It needs new footage, not a recut.
