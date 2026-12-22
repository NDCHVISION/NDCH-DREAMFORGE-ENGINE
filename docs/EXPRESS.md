# DreamForge EXPRESS

The fast lane. One short seed in, one finished reel out. No publishing.
The full five-brain pipeline stays available for flagship "director's cut" episodes.

## Make a reel (one click)

1. GitHub → **Actions** → **Express Reel (render only, no publish)** → **Run workflow**.
   Leave everything blank to render the next seed in `reels/express/seeds/`.
2. When it finishes (about 10–20 min), open the run summary and click the release link
   `express-<REEL_ID>`. It contains:
   - `<REEL_ID>_FINAL.mp4`: the reel, with Suno music if the library has tracks
   - `<REEL_ID>_caption.txt`: the YouTube title and the caption, ready to paste
3. Post it yourself on Instagram and YouTube.

Rendered seeds are logged in `reels/express/rendered.json`, so the next click takes the next seed
(seeds with `"posting_number": null` were never produced and are skipped; see `docs/NUMBERING.md`).
To re-render one, pass its seed path in the `seed` box and anything in `cache_bust`.

## Music (Suno)

**Every reel keeps its prompt and its chosen song (enforced, lib/suno.ts).**

1. The seed carries `suno_prompt`, required from engine 037 (posts as 031): the exact text for Suno's
   "Style of Music" box, the "Exclude styles" text, a title and the model.
   It is always instrumental, because the narration carries the words.
   ```json
   "suno_prompt": { "style": "dark cinematic ambient instrumental, 85 bpm, ...", "exclude": "vocals, piano, strings",
                    "title": "BEARING", "instrumental": true, "model": "v5" }
   ```
2. Generate 2-4 takes in Suno from that prompt and add the MP3s to
   `reels/express/music/<REEL_ID>/candidates/`. A render uses that reel's own candidates
   first, and falls back to the shared `suno-library` release only when there are none.
3. Each full render writes `reels/express/music/<REEL_ID>/music.json` (the prompt, every
   candidate's score, the winner, its window and why it won) and `chosen.mp3` (the song the
   reel went out with; the ElevenLabs ambience when no Suno take was available), and
   rebuilds `reels/express/music/INDEX.md`, one row per reel, so prompts can be compared
   with how they turned out.
4. **Every take is kept, winners and losers.** Each reel's `takes.json` lists every Suno take
   made for it (title, Suno link, length, rank, why it won or lost) and every prompt tried,
   including prompts that never got takes. The audio goes to the `suno-archive` release
   (`.github/workflows/suno-archive.yml`, see `reels/express/music/README.md`), not into git.
   `reels/express/music/ARCHIVE.md` (`scripts/music-archive-index.ts`) lists them all. Before
   writing a new prompt, read ARCHIVE.md: the new reel must not reuse another reel's
   instrument set and key, and an unused take there may already fit.


Upload instrumental Suno MP3s to the GitHub release named **`suno-library`**
(Releases → create `suno-library` once → drag MP3s in). Each render analyzes every track
in that release and picks the best 45-second window for the reel, the same music-intelligence
step used on 016. Keep 6–12 tracks there and swap them out now and then so reels don't share a bed.
Mix in a few electronica tracks for variety. With the library empty, the reel gets
ElevenLabs ambience instead (`music: ambient`), or no music (`music: none`).

**How tracks are ranked.** Each window is scored on its shape (quiet hook, build, pivot, seam)
and, since October 2026, on **voice fit** against the reel's own narration (`lib/audio/voice-fit.ts`):
how much of the music sits in the speech band while words are spoken, level jumps that land on
words, how steady it is, and how alike its last and first seconds are. Voice fit carries half the
score; on takes from one Suno prompt the shape scores all land near 1.0 and cannot rank them.
Windows stop 3 s short of a track's end so a seamless loop has music to carry across.

**Clean narration.** Every render uploads `<REEL_ID>_narration.mp3` (the voice alone, no music or
effects) to the reel's release, so the music can be changed later without re-recording. To
re-score tracks for a finished reel by hand:
`npx tsx scripts/analyze-reel-music.ts --reel reels/express/<ID>.json --video <final.mp4> --narration <ID>_narration.mp3 --dry-run --music a.wav --music b.wav …`

## Write a new seed

Copy any file in `reels/express/seeds/`, rename it (`NDCH_0NN_NAME.json`), and edit the words.
Then run `npx tsx scripts/express-build.ts --all` (or let CI tell you if something's off).
The builder fills in everything else from 016 and refuses a seed that would fail the engine's
validator.

**Rules the builder enforces:** 70–105 words total · second person ("you") · no
`unlock / journey / transform / potential` · the last line ends open (`...`) so the loop flows back
into the hook · each visual prompt ≤ 1000 characters.

### Production rules (from engine 037, which posts as 031; enforced; lib/production-rules.ts)

Learned on 033 BEARING, which ran out of credits halfway and whose table and crack
changed from shot to shot.

1. **Budget the whole reel first.** Before any video is generated, the Runway balance
   must cover every clip the reel still needs, even when a run only generates one or two
   of them (`only_clips`). A run that can't be finished stops before spending anything.
   Price the reel (stills about 8 credits each, image-to-video 12 credits a second) and top
   up first. A render request line `partial_budget=1` overrides this for one run.
   Out of credits: the free routes are in `docs/OUT_OF_CREDITS.md`, and the preflight error lists them.
2. **One room, one master.** Make one master plate of the reel's space first
   (`reels/express/stills/refs/NDCH_<nnn>_master.jpg`) and have every still reference it,
   so the table, the light and the props carry through every shot. A still may also
   reference that reel's own approved stills (for example the previous shot, so a change
   it shows, like a break, carries into the next). It may not reference another reel's
   pictures: they bring their look and their cast with them. The stills plan is refused
   otherwise.

3. **The camera moves with intent** (CAMERA.md). Every clip visual names its camera
   (one move, or the reel's one locked shot), and at most one clip holds the camera
   still. The house look is Gilded Cinematic, and each beat's move comes from what the
   beat means (push-in to gather, arc to turn, crane or pull-back to release).

### Motion that survives Runway (lessons from 036 RECEPTION)

RECEPTION took four renders (about 1,020 credits) because the doors kept breaking. What failed,
and what held, so the next reel is designed around it from the seed:

1. **Don't ask Runway to move hinged things.** Every clip where a door swung came back wrong:
   hinges on both sides of the frame, a door passing through its own frame to hang from the
   other jamb, two leaves swinging against each other. A door that only has to sit there held
   in every clip.
2. **Don't push the camera toward a closed door.** Twice the far door opened on its own, or
   turned into a different door (a brass knob became a black lever, a gap showed a garden),
   as the camera approached it, even with "stays shut" written into the prompt. A sideways
   track past the door, or a push that stops well short of it, held.
3. **Give the motion to things that can't break:** the camera (slow pushes and lateral tracks),
   light and shadow (a cloud shadow crossing the floor), fabric, water, dust. These held on the
   first take every time: the corridor push, the locked closed-door shot.
4. **Stills: image models read "gap under the door" as "the door is open."** Three rounds
   asking for a shadow in the gap under a closed door came back with the door ajar. Put the
   event in the motion prompt instead, from a still of a plainly shut door.
5. **A visible shadow becomes a silhouette.** "A shadow under the door" produced a full
   head-and-shoulders shape across the door face. "The light under the door dims softly, not
   a shape" produced the intended ambiguous change.

6. **Blue bleeding through skin is fixable in post (024 FRAMES).** When a saturated prop
   (the cobalt glasses) leaves a blue smear on the hand that holds it, paint out only the
   blobs that are fully enclosed by skin and inpaint them from the surrounding skin; the prop
   itself touches the background and is left alone. Frames where the prop passes *through*
   the hand can't be repaired this way: cut them and bridge with a very short dissolve.

Engine mechanics learned on the same reel:

- **The free-form `transitions` plan is documentation only.** The engine applies
  `clip_transitions` (with `narration_timing: "anchored"`); without both, every join is a cut
  and the reel runs at voice length (036 v1 came out 33.6 s).
- **Pick clip lengths for their slots.** A clip is slowed at most 10% to fill its window;
  beyond that its last frame is held. A 5 s clip in a 10 s slot freezes for about 5 s, so use
  10 s clips for slots over 5.5 s, and set `section_boundaries` so every moving clip fits.
- **Check hard cuts against the word timings.** A cut at a section boundary lands
  mid-sentence when the previous line runs long; move the boundary (or the sentence) so the
  cut falls in a gap.
- **Close the loop on a camera move, not a door move.** Played in reverse, the opening
  clip's first seconds end exactly on frame one (SSIM 0.99 on 036). This only works if
  `end_title` is off or the title is added after the patch.

### First-frame retention contract (from 033 BEARING on)

Viewers decide in the first two seconds. GRAVITAS (1,106 views) opened on a moment the viewer
has lived ("Most people enter a room and become part of its atmosphere."); the posts around it
that opened on a metaphor to decode (CAGE, THRESHOLD, WARMUP) got single digits. That is one
result, not proof. These are creative quality requirements, not retention guarantees; check them
against the retention curves as reels come in.

Every seed from 033 on meets all of these:

1. **At 0.0 s, a visually consequential event is already happening.** Not a camera drift over a
   still room: something in the frame is moving or changing.
2. **Within the first second, the main action is recognisable.**
3. **By 2.0 s, the central tension or open question is apparent.**
4. **The hook works with the sound off.**
5. **The opening composition reads on a phone screen:** one dominant subject, strong material
   contrast, no reliance on fine detail in near-black.
6. **The requested action is something the pipeline can actually produce:** one continuous,
   physically plausible shot per clip. Do not write internal cuts into a six-second clip, and
   avoid actions video models do badly (force with no movement, precise counts, text).
7. **No passive establishing shot as the default opening.** The wider room comes after the event.
8. **Line one is a lived moment or a plain claim, never the metaphor.** The philosophy comes after.

**What the builder checks automatically** (`scripts/express-build.ts`, from NDCH_033): the hook's
first sentence is 8 words or fewer, and the hook visual does not contain `locked`, `static`,
`near-static` or `establishing`. That is a text check on the prompt, not a check of the footage.

**What needs a person** (stills and clip review, at phone size, sound on and muted):

- [ ] Frame one of clip 1 shows real motion, not a still that starts moving later.
- [ ] The main action reads within one second; the tension reads by two seconds.
- [ ] Anything meant to be still (RUN: the bronze copy) is still in every frame.
- [ ] Recurring objects keep their geometry and direction (RUN: six spokes, clockwise, one speed).
- [ ] The hook still works muted.

Seeds numbered below 033 keep the rules they were written under; rewrite one to this contract
before rendering it.

### Opening audio

The opening sound and the music bed are separate controls, set per seed with `opening_audio`
(`lib/opening-audio.ts`). Without it a reel gets `immediate` with a 0.2 s music fade-in and no
sound event, so nothing is forced to open loud.

```json
"opening_audio": {
  "mode": "immediate",
  "music_fade_in_seconds": 0.2,
  "sound_event": {
    "prompt": "Close-miked small flywheel engine running at a steady slow rhythm ...",
    "duration_seconds": 6,
    "gain_db": -10,
    "fade_out_seconds": 2
  }
}
```

| Mode | Opening | Sound event |
|---|---|---|
| `immediate` | Music from 0.0 s after its fade-in (default 0.2 s, 0 allowed) | Optional, at 0.0 s |
| `impact` | A sound event at 0.0 s; music enters on its own settings | Required, at 0.0 s |
| `silence` | Nothing but the voice until the event; music starts with it unless `music_start_seconds` says otherwise | Required, `start_seconds` > 0 |
| `fade` | The old gradual fade (1.5 s unless set) | Optional, at 0.0 s |

- `sound_event` takes a `prompt` (generated with ElevenLabs sound generation, 0.5–22 s) or a
  repo `file`, never both. It is trimmed, faded out over `fade_out_seconds`, and laid over the
  voice and music without renormalising, so the voice level does not change.
- After the event is mixed in, a limiter holds the track at about -1 dBFS, and the generator
  measures the result: a sound event at 0.0 s must be audible in the first 0.3 s, and the peak
  must stay under -0.5 dBFS. If either fails, or the event cannot be generated, the run stops
  before any Runway credits are spent. Results are written to `/tmp/opening-audio-check.json`.
- The same fade-in and start settings apply to the Suno mix (`analyze-reel-music.ts`).
- What code cannot judge: whether the event sounds right and sits well under the voice. Listen.

### Narration timing and transitions

`"narration_timing": "anchored"` keeps one natural ElevenLabs read but starts each section's
narration at its window (0 / 6 / 20 / 29 / 38 s, plus 0.15 s), using the word timings; subtitles
shift with their words. Clips are conformed to their windows (trimmed when long, slowed up to
10% when slightly short, a held frame only for a bigger gap), so line and picture stay together.
Without it, a short script finishes early and lines play over the wrong shot.

`"clip_transitions"` (needs anchored timing) sets each boundary, following TRANSITIONS.md:

```json
"clip_transitions": [
  { "after_clip": 1, "type": "dissolve", "seconds": 0.6, "note": "shape match" },
  { "after_clip": 2, "type": "cut", "note": "hard cut on the beat" }
]
```

A dissolve of d seconds borrows d/2 from each clip, so boundaries and the 45 s length hold.
Unlisted boundaries are cuts. Light match, shape match and push-dissolve are dissolves whose
effect comes from framing; say which in `note`.

### Motion in the middle (lesson from 034 RUN)

Plan movement into the middle sections (build, pivot, resolution) when the seed is written,
not in the edit. RUN's clips 3 and 4 came back with flaws (a surface that changed mid-shot,
a casting that changed shape), so the edit kept only their clean stretches and slowed them
2x and 1.8x to fill 9 s windows. The reel held up, but 20 to 38 s became 18 s of near-still
picture right where it should build toward the resolution.

- Give every middle visual a camera move plus one more thing that happens in the shot
  (a reveal, a hand entering, light crossing), so 9 s has two beats, not one.
- Write each Runway prompt for a motion that model can hold for the whole clip; risky
  motion (objects turning in hands, fast spokes) is where it breaks.
- When the clean footage is shorter than its window, shorten the window
  (`section_boundaries`, as BEARING did at 35 s) before slowing the clip. Keep any retime
  at 1.25x or less; past that, motion reads as slow motion.

### Using part of a clip (`clip_source_seconds`)

`"clip_source_seconds": { "5": [0, 4.0] }` uses only those seconds of clip 5, slowed (up to 2.5x)
to fill its slot. Use it to cut a clip before it goes wrong (036: the man walked through the
sofa after 4 s) instead of paying to regenerate, and to slow a 10 s clip gently into an 11 s
slot instead of freezing its last frame (`[0, 10]`). Needs `narration_timing: "anchored"`.

### Loop light (`loop_light`)

`"loop_light": { "color": "#FFF1DC", "strength": 0.55, "head_seconds": 0.9, "tail_seconds": 1.2 }`
warms the last shot toward a light colour and opens the first shot in the same light, settling to
its natural look, so the replay comes out of the light the reel ended in. Applied to the picture
before captions and the title are burned. `strength` is capped at 0.75 so it never becomes a flat
flash. Use it when the last and first shots are different places (036: the warm room he walks
into, then the boy at the closed door); a reel whose last frame is its first frame doesn't need it.

Add a shape match with `"head_zoom": 1.28, "zoom_center": [0.7, 0.5]`: the first shot opens that much
closer, held on that point, and eases out to its normal framing over `head_seconds`. Pick the zoom
and centre so a form in the first frame lands where the same form sat in the last (036: the boy's
door frame where the open doorway was).

`"loop_music_lift_db": 5` (0-8) lifts the music bed after the last word, ramped over 0.8 s, so the
bed carries into the replay instead of sitting at its under-voice level and dropping out of earshot
before the first line (036 failed the sound seam by 2.6 dB without it).

### Music mood

`music_mood` is `cinematic` or `electronica` (both dark), or `uplifting` (warm piano and strings,
opening into a bright resolution) for reels that end in hope. It sets the ElevenLabs ambience
prompt and the Suno search string.

### Section timing (`section_boundaries`)

The default grid is 0/6/20/29/38/45. When a line is much shorter than its window the
picture sits on dead air, so an anchored seed can set its own: six whole seconds, each
section's start and then the end, 25-59 s in all, no section under 3 s.

```json
"section_boundaries": [0, 5, 12, 19, 28, 34]
```

Rule of thumb: a window is its line plus about 1.5 s of breath; give a visual event
(a snap, a reveal) the seconds it needs after the line. Sound events and the end title
are on the reel timeline, so move them with the windows.

### Sound effects and end title

`sound_events` (optional, up to 6) puts a sound on a moment the picture has to sell,
such as a chain snapping or a door closing. Each one is generated once with ElevenLabs
from `prompt` (or read from a repo `file`) and laid over the voice and music at
`at_seconds` on the reel timeline, through the opening event's limiter:

```json
"sound_events": [
  { "at_seconds": 21.4, "prompt": "a taut steel chain link snapping...", "duration_seconds": 2.5,
    "gain_db": -6, "fade_out_seconds": 1, "note": "the snap" }
]
```

`end_title` sets the reel's name in spaced capitals over the closing shot,
as on the covers. It fades in at `start_seconds` and fades out over `fade_out_seconds`
(default **0.5**) ending on the reel's last frame, so the loop point lands on a clean frame;
set `fade_out_seconds: 0` to hold the title to the last frame instead. It is burned
with the captions, so it needs subtitles on. Defaults: white, 76 px, 22 px letter spacing,
centred 46% from the top (sizes are on the 1280-px caption canvas).

**End title rule (from 033 BEARING on, standing).** Every express reel closes on its name.
A seed that leaves `end_title` out gets the BEARING setting automatically: the
`episode_name` in capitals, fading in over 1.2 s, 2.2 s after the closing section starts
(38 s → 40.2 s on the default windows), centred 12% from the top so it clears the readable
captions and the subject, and fading out over the last 0.5 s so the replay starts clean
(standing rule since the 029 PRESENCE review: a held title pops off at the loop). At render the title never lands on the closing line: if the last
word ends later than the title's start, the title waits until 0.4 s after it. A seed may set
its own `end_title` (any field above) or `"end_title": false` to go without. Engine:
`END_TITLE_RULE_FROM` and `ruleEndTitle` in `lib/end-title.ts`.

**End card (from 031 SAME IRON on, standing).** After the final mix, every express reel gets a
HyperFrames end scene (`scripts/end-card.ts`, template `hyperframes/end-card-template`): over the
last 1.6 s a scrim darkens the upper frame (hiding the burned-in end title), then
"posting no. / TITLE / gold rule / LINE" comes up in Cormorant; the reel's last frame holds 2 s
so the line can be read, and everything clears before the end so the loop stays clean. The Suno
bed continues under the hold (same track, from where the mix left off, gain-matched, 0.5 s
crossfade); with no Suno track the reel's audio fades out. Mastering and the loop seam check run
after it. The line is the last sentence of the seed's `quote` when that is 5 words or fewer;
set `"end_card": { "line": "..." }` to choose it, or `"end_card": false` to go without. If the card
fails to render, the reel ships without it (the burned-in end title stays) and the run summary
says so. Engine: `lib/end-card.ts`. Adds about 5 minutes of CPU render to the run; no credits.

**Moving hold (037 MAYBE on).** A frozen last frame reads as a paused video. To hold on footage instead,
put a 2 s, 24 fps, 1080x1920 clip at `reels/express/presets/<REEL_ID>/hold.mp4`. It has to continue the
last shot and end on the reel's first frame. No file means the still hold, as before.

```json
"end_title": { "text": "BEARING", "start_seconds": 41.2, "fade_in_seconds": 1.2 }
```

### Not in this version (possible later work)

- **Sub-second cuts inside the hook.** Each section gets one generated clip today, so the
  hook (0–6 s) is one continuous shot. Allowing two or three short clips in the hook is an
  engine change to scene planning and assembly; test single-shot openings against retention first.
- **Variable reel length.** Every express reel is 45 s with fixed section windows
  (0/6/20/29/38/45). Shorter reels (25–30 s) would need new windows, validator rules and
  timing tests.

### Looping

Every reel loops with no seam in picture, sound or words: see [LOOPING.md](../LOOPING.md).
From 035 on the engine carries the music bed across the loop point (`loop_audio: "seamless"`),
and every render is held to a loop seam check before it is released: a failed seam fails the run
unless the seed sets `loop_seam_waiver` with the reason. From 036 on, anchored reels
end 2.5 s after the last word (`end_tail_secs`) instead of holding to 45 s.

### Captions

Every reel's captions share one size, place and halo, and their colours hold contrast on any frame; a soft scrim is added only behind cues that land on a bright background: see [CAPTIONS.md](../CAPTIONS.md). From 035 the build sets `finish.subtitle_layout: "readable"` and refuses caption colours that fail the contrast check; set `caption_colors` to give the words lighter colours than the picture's palette.

### Casting rule (standing until the owner changes it)

NDCH casting is **diverse**, a huge part of the brand (owner, 2026-12-09): any heritage works,
majority-group people included, and the people on screen should vary across the series. Casting is
chosen, never left to the model: every still prompt that shows a person or hands **names their
complexion or heritage** ("two bare hands with warm brown skin", "an East Asian man in his fifties",
"a White woman with pale freckled skin"); image models default otherwise, and the motion clip
inherits whatever the still shows. The stills builder rejects a prompt that shows people without it,
from engine 037 (posted 031) on (`CASTING_RULE_FROM` in `lib/stills-plan.ts`). No unintended racial
juxtapositions. From 2026-10-26 to 2026-12-09 the rule was brown skin or a racially ambiguous
complexion only; reels made then keep their casting.

### People rules (from 029 PRESENCE, 030 FRAMES and 034 RUN)

Reels with a person in them resonate more than object-only reels, and who is on screen is a
statement. Put a person in every reel where the idea allows, and cast deliberately: vary age
and gender across reels, and elders count. What made people work in the clips so far:

1. **Cast specifically.** Age, heritage, skin, hair or beard, build, one outfit, plus "real skin
   texture with visible pores" (PRESENCE: "mid-twenties, mixed heritage, warm light-brown skin,
   3B curls, charcoal crew-neck"). Vague casting gets a generic face. The casting rule above
   still applies.
2. **Lock the face first.** Approve one face still, save it in `stills/refs/`, and reference it
   (`@face`) in every later still. PRESENCE's face held across four shots this way.
3. **One person, one outfit,** the same in every shot they appear in.
4. **Small human motion only:** breathe, blink, turn the head, a look, a slight smile, holding
   still. No objects turned or handled in the hands, no walking toward the camera. RUN's casting
   changed shape the moment the hands turned it.
5. **Pose the action in the still.** If the person holds something, the still shows it already
   held; the clip only adds the look and the camera move.
6. **Every motion prompt says** "his/her face keeps its shape and features in every frame" and
   "no new people".
7. **Frame for the model:** an intimate close-up, or far away / from behind. A mid-distance face
   doing a task is the riskiest shot.
8. **Light the face like the reel:** one key light, near-black background, and the face in the
   upper third so captions (28% up) never cover it.
9. **Direction, not a rule: more people.** Reels with a person resonate, so lean toward people,
   and when there is one, show them early (RUN's elder arrived at 29 s, then 23 s, after much of
   the audience had gone). Dynamism comes first, though: a reel may lead with an animal, which we
   haven't done yet, or with pure mechanics when the idea is stronger that way.

### Universal Viewer Law

A seed must land for a stranger who has never heard of NDCH. The builder refuses
narration that names the creator or brand, launch or "new episode" framing, and follow or subscribe asks.
Before you queue a seed, read every line and ask: could anyone say this about their own life? Keep the
villain out, leave out anything that reads as a message aimed at one person, prefer a principle to a
declaration ("Presence is not access", not "My presence is not your access"), and list at least two kinds of viewer who would see themselves in it under
`universal_viewer_check.entry_points`. Unreviewed seeds go in `reels/express/drafts/`; the render queue
only reads `reels/express/seeds/`.

### Seed prompt (paste into any AI chat)

> Write a DreamForge EXPRESS seed as JSON, same keys and shape as this example:
> `<paste reels/express/seeds/NDCH_036_RECEPTION.json>`
> Theme: `<one line>`. Physical metaphor: `<object or phenomenon>`. Music mood: cinematic | electronica.
> Rules: narration 75–95 words across hook/build/pivot/resolution/mobius_close; second person; no
> "unlock", "journey", "transform", "potential", no em-dashes; the mobius_close line ends with "..."
> and reads naturally back into the hook's first sentence; the hook's first sentence is a moment the viewer has lived or a
> plain claim (8 words or fewer), not a metaphor, and the hook visual is already moving on frame one
> (never a locked, static or establishing shot); each visual is one vivid 9:16 shot
> under 300 characters naming the palette hex codes; title_hook is the most quotable line, under
> 50 characters. The reel must work for a stranger who has never heard of the creator: no brand or creator
> named in the narration, no villain, no launch or episode framing, no follow asks; first person only if any
> viewer could say the line about their own life. Casting is diverse (any heritage, varied across reels); any person or hands on screen have their complexion or heritage stated in the visual. Output only the JSON.

## Costs

About the same Runway spend per reel as the 004–016 era (5 clips, one per segment).
`cache_bust` blank means a crashed run resumes from cached clips instead of paying again.
