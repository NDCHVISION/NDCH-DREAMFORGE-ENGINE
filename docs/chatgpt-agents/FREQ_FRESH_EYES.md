# FREQ fresh-eyes check with GPT-6.3 Astra

Closes the "fresh eyes" and "thumbnail size" lines that are still open in the FREQ QC files
(`freq/tracks/001_I_LOVE_MYSELF/qc/`, `003_.../qc/QC_FREQ_003.md`, `004_.../qc/QC_FREQ_004.md`,
`005_I_PRIORITIZE_MYSELF/qc_FREQ_005.md`). Astra watches and listens in one pass, which a stills-and-transcript
review can't.

Astra covers: "someone who did not make it watches the Short and says what it is about", the full watch-through,
and the cover at thumbnail size. It does **not** replace the human lines: listening on four systems and the
one-earbud binaural test stay with the owner (a model hearing a file is not a phone speaker or a car).

Cost: nothing beyond the ChatGPT plan. Time: about 20 minutes.

## Setup

1. Download from YouTube Studio (Content > video > ⋮ > Download) so Astra sees what viewers saw:
   - the YouTube **Short** for FREQ 001, 003, 004, 005 (FREQ 001: the 3-minute binaural cut is what's posted);
   - each one's **vertical cover** and **YouTube thumbnail** from `freq/tracks/<NNN>_*/covers/` (or Studio).
2. ChatGPT: new chat, model **GPT-6.3 Astra**, highest thinking level. Not inside any project.
3. Blind: no titles in the messages, no views, no mention of who made it.

## Message 1 (paste as is)

```
You are a first-time viewer, then a strict editor. I will send four short vertical music videos, one per message, each with its cover images. For each one:

1. Watch the whole video once with sound. Before anything else, in one sentence, say what the video is about and who it is for, as a stranger scrolling past would understand it.
2. Say at what second you would have swiped away, if you would, and why (what you saw and heard at that moment).
3. List up to 5 faults you can see or hear, each with a timestamp (m:ss), what is wrong, and one fix an editor working in code can make. Look for: an opening that is not already moving and striking at frame one, the first sung line not starting at 0:00, captions that are hard to read on a phone or sit in the bottom button zone, dead air, music drowning the vocal, frozen or flickering frames, figures dancing, swaying or posing (the brand is grounded and masculine; purposeful movement only), an ending that holds long after the last line, and a loop that jumps instead of flowing back to the start.
4. Covers: look at each cover as it would appear at about 200 pixels wide in a feed. Is the title readable at that size? Does anything important get lost? Is a logo visible?
5. Do not invent problems to fill a list. If something works, say so in one line.

Reply to this message only with "Ready".
```

## Messages 2 to 5

Attach the Short plus its two cover images, and write only: `Video 1 of 4.` (then 2, 3, 4).
Order: 004, 001, 005, 003 (mixed so the newest engine isn't always seen first).

## Where results go

Copy Astra's four answers into a file and give it to Claude. Claude records them under each track's QC file as
"Fresh eyes (GPT-6.3 Astra, <date>)", ticks the fresh-eyes and thumbnail lines only where Astra's one-sentence
summary matches the track's intent, and turns any real fault into a fix or a re-render. A swipe-away second that
repeats across tracks goes to `docs/LESSONS_*.md` as a candidate rule, never straight into a gate.
