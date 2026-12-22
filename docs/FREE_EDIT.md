# Free edit lane: raw clips to a finished cut

Owner asked 2026-12-21, from a darveloff Instagram reel (a free AI video editor made of Google Antigravity,
HyperFrames, FFmpeg, Whisper and Edge TTS). The hub already had most of that. Two ideas were missing, and this
lane adds them, written from scratch: **cutting raw footage from a list instead of a timeline**, and **learning the
style from reference reels**. We learn from our own best reels, not someone else's. Edge TTS is left out: it is an
unofficial route to Microsoft's voices, so commercial rights are unclear, and NDCH has its own voices.

Cost: nothing. It runs on the machine's CPU with ffmpeg and Whisper (`pip install faster-whisper`).

## A whole video for free

| Step | Free route |
| --- | --- |
| Stills | ChatGPT project or FLUX (`docs/OUT_OF_CREDITS.md`) |
| Shots | Wan 2.2 on the free lane, `video-wan`, 5 s each (`free-gen/README.md`) |
| Voice | `tts-chatterbox` on the free lane, then `scripts/assemble-free-voice.py` |
| Music | The Suno library, or `music-ace` |
| **Edit, captions, mix, master** | **This lane** |
| End card | `scripts/end-card.ts` |

The free lane's daily quota is the limit, not the edit: 40 s of film is about 9 Wan shots.

## Use it

```sh
# someone talking on camera: dead air, fillers and repeated lines come out
npm run edit -- plan raw/part1.mov --id human_condition_p1

# silent clips under a voiceover, with a song ducked beneath it
npm run edit -- plan clips/ --id night_shift --voice voice.wav --music song.mp3

# silent clips cut to a song, 30 s
npm run edit -- plan clips/ --id night_shift --kind montage --music song.mp3 --length 30

npm run edit -- render renders/edits/night_shift/edit.json --draft   # check a change
npm run edit -- render renders/edits/night_shift/edit.json           # finished file
```

`plan` renders nothing. It writes `edit.json` (the edit, readable line by line) and `sheet.jpg` (a frame of every
shot). The agent corrects the list; `render` builds exactly that. Raw files are never changed, and `renders/` is
git-ignored. Finished files go on a release, as always.

### edit.json

| Field | Meaning |
| --- | --- |
| `segments[]` | `src`, `in`, `out` (seconds in the clip), `zoom` (1 to 2), `focus` ([across, down], 0 to 1), `push` (slow push in, 1 to 1.5) |
| `dropped[]` | Talking only: what came out and why. Move one back into `segments` to restore it, then add its words to `captions.words` |
| `clip_transitions[]` | Same as a reel seed, `note` required. Montage only |
| `voice`, `music` | `music.startSecs` and `music.gainDb` pick the part of the song and its level |
| `captions` | House caption style, enforced. `words` carry the timings on the finished timeline: if you change segment lengths in a talking edit, shift them too |

## Style profile

`style/ndch-winners.json` holds what our best pieces have in common, measured by `npm run style -- learn`:

| Reference | Why it is in |
| --- | --- |
| 023 AXIOM | 151 YouTube views, the most of the five reels in the Dec 13 trial |
| 031 SAME IRON | 51 YouTube views, top Short of its window |
| MOTICLIPS 001 THE ASCENT | 142 Instagram views, 8.9 times the median |

**Read it with care.** Three references and view counts this small show what these pieces look like, not why they
were watched. So the profile never blocks a release, and where a reference broke a later rule the rule wins:
AXIOM opens on a 10 s shot and THE ASCENT runs one to 4.2 s, so every shot length is held to rule 37's 4 s.
020 SECOND MOVE (138 views) belongs here too, but its file isn't in the hub or on a release. Caption size and place
are not learned: `CAPTIONS.md` already fixes them.

Add a reference when a piece clearly beats its median: edit `style/ndch-winners.sources.json` (our own renders only,
with the view count in `why`), rerun `learn`, commit both files.

`npm run style -- check <cut.mp4>` compares any render.

## Limits

- **Recutting an existing reel? Start from its approved clips** (`reels/express/presets/<ID>/`), never the raw stems on
  the release. The 037 trial used the stems and brought back a fall and a horse scene the owner had already had fixed.
- **Whisper usually leaves out "um" and "uh".** The gap around one is often cut as silence anyway; listen for the rest.
- **It can't see.** It places shots by movement and line breaks, not meaning. Matching picture to words is the agent's pass.
- **720p sources go soft** past about 1.5x zoom. Use 1080p stems for close punch-ins.
- **No loop.** The last frame is not matched to the first (`LOOPING.md`); choose the closing shot with that in mind.
- A 43 s cut takes about 5 minutes to finish on two cores, under 2 as a draft.

## Trial log

| Date | Piece | Result |
| --- | --- | --- |
| 2026-12-21 | 037 MAYBE recut from its five stems, its narration and its song (trial only, not for release) | The first draft failed `hold` and `stall`: a 1.28x punch-in still read as the same shot. The default is now 1.6x and quiet shots get a slow push. After the agent's pass on `zoom` and `focus`: every gate check passes, 1080x1920, 11.5 Mbps, -14.3 LUFS, -1.3 dBTP |
| 2026-12-21 | On-camera mode, on a made-up test clip: MAYBE narration with silences and one line repeated, over a stem | 17.8 s to 12.0 s, the repeat removed; transcribing the cut again gave back every kept line. **Not yet tried on real on-camera footage** |
