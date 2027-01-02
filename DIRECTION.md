# NDCH direction: decided before frame one

Owner asked 2026-12-03, binding from engine 038 (posted 032). 037 SAME IRON was drafted
before this rule and keeps its plan. Enforced in code: `lib/production-rules.ts` (rule 4),
checked by `scripts/express-build.ts`, tested in `direction-rules.test.ts`.

## Why

A one-line prompt leaves the model about a thousand choices to make, and it makes the
safest one each time: neutral mood, default colour, flat depth, one steady speed. That
is what makes AI video look cheap. Work that looks like a studio made it had those
choices made in advance, in four areas: movement, light, camera, sound.

- **Camera** is already law (CAMERA.md, rule 3).
- **Sound** is already law (sound direction schema, the opening-audio and mix rules).
- **Light** and **movement** were only house style. Rule 4 makes them law.

## Rule 4: every clip visual names its light and gives its movement a shape

**Light.** Name one motivated source or quality: a high window, low sun, the forge's
glow from below, rim light, a shaft of light through haze. Gilded Cinematic still sets
the palette (CAMERA.md); this rule makes each clip say where its light comes from.

**Movement.** Nothing moves at one steady speed. Each clip uses at least one of these
principles from Disney's *The Illusion of Life* (Thomas & Johnston, 1981):

| Principle | What to write in the visual |
|---|---|
| Ease in / ease out | "eases into the turn", "settles", "comes to rest", "gathers speed" |
| Anticipation (pull back, then act) | "draws back before she strikes", "coils", "leans back before he rises" |
| Follow-through / overlapping action (the body stops, the parts don't) | "the cloak settles a beat later", "sparks keep drifting after the hammer stops", "the chain keeps swinging" |

The build stops with a message naming the clip and what it's missing. It never
rewrites the prompt itself.

## Coded motion (Remotion: title cards, REALMS, FREQ inserts)

Linear motion is not allowed. Every `interpolate()` under `remotion/src` passes an
`easing` (use `theme.ease.*`), or carries a `// linear-ok: <reason>` comment on or just
above the call (e.g. a progress bar that has to move at a constant rate). Springs count
as eased. `direction-rules.test.ts` checks this on every CI run.

Source: the clipcat.app reel the owner shared 2026-12-03 ("If your Claude AI animation
looks cheap…"), checked against *The Illusion of Life*.

## Rule 5: presence (no dancing, no soft poses)

Owner asked 2026-12-05 after rejecting the first FREQ 004 render. Binding for every NDCH reel, FREQ and REALMS
from now on. Enforced in code: `presenceProblems` in `lib/production-rules.ts`, tested in `direction-rules.test.ts`,
which also runs it on the Shots section of every `freq/tracks/*/TREATMENT.md`.

The brand is grounded, strong and masculine. People on screen move with purpose: walking, running, training,
working, washing, climbing, standing their ground. Movement can be fast, constant and even psychedelic around them.
A figure standing still the whole time is not the answer either.

- **Never dancing.** No dancing, swaying, bouncing, grooving, shimmying, twirling or moving the body to the beat for
  its own sake. When a movement lands on the beat, it's because the work does (a footfall, a strike, a splash).
  The music drives the light, the world, the particles and the camera.
- **No soft poses:** hands on the head, hands on the chest or heart, hands on the hips, hugging or holding himself,
  arms flung wide, head thrown back, gazing up in rapture.
- **Faces:** a face shown has to hold up at full size. The procedural engine's heads don't, so engine-v2 keeps the
  hood rule; a lit face goes in only from photoreal footage.

The check flags those words in shot descriptions and prompts. It doesn't rewrite anything; it names the shot.

## Rule 6: framing (nothing that carries the piece leaves the frame)

Owner asked 2026-12-06, after THE ASCENT reel v1 cropped its 4:5 slides to 9:16 and lost the emblem on three
slides and the operator on FIRE. Binding for every NDCH reel, art reel, FREQ and REALMS video.

- **Make the master in the delivery format.** Art that will also be a reel is either made at 9:16 or extended to
  9:16 by masked outpainting (free-gen engine `image-outpaint`), with the approved original put back over the
  middle pixel-exact (`art/ascent/composite.py`). A 4:5 slide is never cropped to fill 9:16.
- **Protected elements stay in.** Each shot or slide lists its protected boxes: the set line or caption, the
  emblem, and every figure or object that carries the idea. The line is fully inside the frame (48 px margin)
  from the moment it is spoken to the end of its shot; the emblem fully inside for at least 85% of the shot;
  each figure at least 90% inside for at least 85% of the shot.
- **Checked in code, before the render.** `framing.py` replays the render's own camera path frame by frame
  against `framing.json` and stops the build with the slide, the element and the time it leaves. It doesn't move
  the camera itself; it names what to fix.

## Rule 34: AMEA, the reasoning standard for every reel

Owner asked 2026-12-06. Binding for every NDCH reel from the next concept on, and for FREQ, REALMS and art reels;
it applies to whoever does the work (a Claude session, Claude Duet, ChatGPT, Perplexity). The full prompt, sections
1 to 17, is in `docs/AMEA_v2.md`: paste it whole in front of any outside model, with the reel brief after TASK.
Inside the hub, this rule is how AMEA applies to a reel.

**1. Bring in the disciplines the reel needs, and only those.** A reel usually needs a philosopher or essayist
(the idea), a screenwriter (the line), a director and cinematographer (CAMERA.md, rules 3 to 6), a sound designer
(Suno prompt, mix, opening audio), a retention strategist (GROWTH_PLAYBOOK.md: hook, sends, saves) and the brand's
keeper (palette, casting, presence, voice). Where two of them pull apart, the brief and the evidence decide, and the
choice is written down.

**2. Name the brief and what's underneath it.** The brief is what the owner typed. Underneath, every reel has the
same aim: a stranger stops within the first 2 seconds, watches to the end, sends it to someone, and it beats the reel
before it. The concept says how this reel does that, and what could undermine it: too on the nose, preachy,
derivative, reading as the creator's own story, a revenge fantasy.

**3. The house rules are the success criteria, as hard constraints.** Opening rule (lived moment or plain claim,
first frame in motion), universal viewer, casting, presence (rule 5), camera (rule 3), light and movement (rule 4),
framing (rule 6), captions, transitions chosen for each join, seamless loop, a beat after the last word, end title,
no promises, voice (dark, gritty, motivational; never "the noise" or "the work" as crutches), render standard
(clause 17). A good idea that breaks one goes back for a fix; it doesn't ship as an exception.

**4. Facts come from the files.** Style ids, selection rules, durations, frame rates, voices and numbering are read
from the hub (`engine/viral-reel-engine.json`, `docs/NUMBERING.md`, `docs/EXPRESS.md`), never from memory or an old
JSON. A concept that cites a selection rule quotes the one the engine actually has. No made-up numbers or quotes in
lines, captions or post copy.

**5. Attack it before showing it.** Before a concept, script or prompt is presented, write the strongest objection a
sharp critic would make, from a stranger scrolling, a rival channel or a film editor, and fix it. Put it next to the
previous reel and say where this one is stronger. The maker's own score is a first pass (clause 16); the PR review by
another session and the owner's merge are the verdict.

**6. Don't stall.** A reversible creative choice gets the best reading, stated in one line, not a question. Ask only
when a wrong guess would spend credits or can't be undone (Runway, paid generations, posting).

**7. Show the deliverable first, then the check.** Every new concept JSON carries an `amea_review` block after
`concept`:

```json
"amea_review": {
  "disciplines": ["philosopher", "screenwriter", "director", "sound designer", "retention strategist"],
  "brief": "what the owner asked",
  "underlying_aim": "what the reel has to do for a stranger",
  "house_rules_checked": ["opening", "casting", "presence", "camera", "light_movement", "framing", "captions", "transitions", "loop", "end", "voice"],
  "strongest_objection": "the critic's best shot",
  "fix": "what changed because of it",
  "vs_previous_reel": "where this one is stronger",
  "unverified": "what could not be checked yet, and why"
}
```

Not yet enforced in code: today the block is checked in PR review. A missing or empty block is a review failure.

## Rule 35: the first two seconds, then peaks and valleys

Owner asked 2026-12-07, after 035 BACKWASH. The viewer decides in about 1.5 to 2.5 seconds
(creator data puts the swipe decision near 1.4 s on Reels, 1.7 s on TikTok and 2.3 s on Shorts),
so a reel is cut like a heartbeat, not a slope.

1. **Frame one is already the most striking image in the reel, or its promise.** Mid-action,
   something the eye has not seen before (035's best frame, the two waves colliding, sat at 15 s:
   too late). Plan the "damn" shot first and open on it, or on its first half. A face alone is
   not enough unless something impossible is happening around it.
2. **Peak, mellow, peak.** Map the reel before prompting: hook peak (0-2 s), a breath to set up
   the idea, a second peak by about 8-12 s, a valley for the line that lands the meaning, a final
   peak or image before the turn, then the quiet loop. Write the map into the seed as
   `pacing_map` and check every clip against it.
3. **A pattern break every 2-3 seconds** while energy is high: a new scale, a cut on a word, a
   sound hit, a speed ramp. Never hold one composition longer than its idea needs.
4. **The argument is shown, not only said.** If a line names a mechanism, one shot makes it
   visible (035: "breaks the wave behind it" needed the collision, not a wave hitting a wall).
   A free option for this, and for hooks, pattern breaks and end scenes: a coded insert from
   `.claude/skills/code-3d-inserts/` (an exploded view with labelled parts, or gold line art).
   See its `CREATIVE_USES.md`. For a lit, physical 3D shot instead (forge, fog, moonlight, a summit,
   product light), `.claude/skills/cpp-3d-styles/` renders one free in C++; start from its
   `SHORTLIST.md`. Offer either when planning; never required.
5. **Research before the concept, not after the render.** Look at what top accounts in the niche
   open with, then decide the hook frame.
6. **Measure it (added Dec 11, 2026, after THE RECALL S3).** Run `python3 scripts/motion_profile.py`
   on every render. The first second must move more than the reel's median second, and the climax
   must move: S3 v1 opened at 1.2 (its stillest second) and its peak line played over a still
   picture. v2 fixed both: a 1.4 s cold open on the reel's strongest motion beat (the fish erupting,
   jaws snapping shut to black, then the story starts), and a camera that holds tight then falls and
   lands on the line's last word. For a story reel the cold open is a flash of the peril to come,
   never the resolution, and the end card dissolves back into it so the loop still closes.

## Rule 36: a second pair of eyes that watches and listens

Owner asked 2026-12-13. Claude builds renders in code but cannot watch them with their sound. Before
any render is published, run the `gemini-review` skill (`npm run review:gemini`, or the **Gemini review**
workflow) on the exact upload file, after the kind's machine gates pass. Gemini 4 Neon grades it against
these rules with timestamped findings; Claude triages each one (fixed, or rejected with the rule that
overrides it), re-renders and re-reviews. The loop stops at PASS or after 3 rounds, and the owner gets the
render with any open findings. Commit `reviews/<SLUG>/round-<N>.json` and `.md` with the render's PR.
Gemini never overrides a hub rule, the concept or the owner's approval.

**If Gemini fails for the agent, the owner runs it** (owner, Dec 29, 2026: "if gemini fails with you let me run it, cause
usually it works"). Two failed tries (an error, a hang over 5 minutes, or an empty reply; the second in a fresh chat) and
the agent stops trying and hands it over the same day. Never keep retrying for days, skip the review, or call it passed.
The handoff has everything in one message: the exact file and where it is, the finished prompt in a copy box, and where
to paste Gemini's answer. A low score or a refusal is an answer, not a failure. The same goes for plan
reviews (rule 42). Steps: `.claude/skills/gemini-review/SKILL.md`, "When Gemini fails".

## Rule 37: the release gate (what the Gemini trial found, made permanent)

Owner asked 2026-12-13, after the Gemini review trial (docs/GEMINI_REVIEW_TRIAL_2026-12-13.md) flagged the
same four faults on every reel and no machine check covered them. From reel 042 (engine number) the
Express workflow runs `scripts/release-gate.ts` on the final file before the upload, so a reel that
fails is never released:

- **hook-text**: the first caption is on screen by 0.10 s (the hook line from frame one).
- **voice-gap**: no gap over 1.5 s between spoken lines (the longest planned voice hold).
- **hold**: no single composition held over 4 s before the last line; break it with a cut, punch-in or
  new angle (a moving camera alone does not count; Gemini flagged 8-12 s camera-move holds).
- **stall**: no 2+ seconds where the picture all but stops moving (under 1.0 on the motion_profile scale).

A **stall** or **hold** failure confined to one stretch of 6 s or less is fixed by the agent with a pickup
(rule 41) before anyone reaches for a waiver or a full regeneration.

A pass belongs to one file: the report carries the video's sha256. Before posting, run
`npm run release:gate -- <video> --verify <report.json>`; a re-encode or trim after the gate fails it.

A failed check ships only with a reason in the seed's `release_gate_waiver` ({ "<check>": "<why>" },
a sentence). The limits are locked by `release-gate.test.ts`: tighten them on purpose once reels pass
cleanly, never loosen them to get one reel out. Gemini findings that recur across reels become new
checks here, so a fault caught once stays caught.

## Rule 38: write for the cold viewer (every story, every slide, every line)

Owner asked 2026-12-15, after THE RECALL S4 (THE TABLE). Assume the person seeing it has never seen the
series, never heard the tale and never met the characters. Most views come from people who were never
following, and a carousel or reel can be met on any slide or second. Applies to THE RECALL, reels,
MOTICLIPS, carousels and any piece that tells a story.

1. **Name who acts, on every slide or line.** Never open on "he", "they" or "it". A character's first
   appearance says who they are and, if it matters, what they are to the others ("Anansi had six sons",
   "the son who builds roads", "the tortoise"). Nicknames and Akan names come after, never instead.
2. **No borrowed context.** Nothing depends on an earlier season, an earlier slide the viewer may have
   skipped, or knowing the original tale. If a line only works for someone who knows the story, rewrite it.
3. **Each beat stands alone.** Every slide or line, read by itself, still tells a viewer what is
   happening. Two lines max per slide; the first carries the action, the second the turn.
4. **Tell the source story straight.** Retell the folklore faithfully and in order. Cut invented beats
   that blur it (the S4 bible's truce and night-watch slides were dropped for this); our own work goes
   into the lines, the images and the closing question.
5. **Close on a question aimed at the viewer**, in plain words, that lands even without the story
   (S3: "Who caught you when you fell?", S4: "Who have you sent to wash their hands?").
6. **Check before images.** A season's STORY.md lines are read cold (as if never seen) and pass 1 to 5
   before any character lock or slide is generated. Seasons 5 to 10 in the series bible predate this
   rule and must be rewritten to it before production.

Worked examples: `art/recall-s3/STORY.md` (Lines v3) and `art/recall-s4/STORY.md`.

## Rule 39: every reel has a story shape, mapped before the prompts

Owner asked 2026-12-19, after Kurt Vonnegut's "shapes of stories" lecture (via a Tuan Le post), for more
relatable storytelling. Binding from engine 043 (posted 037); 042 SOUNDING was drafted before it and keeps
its plan. Enforced in `lib/story-shapes.ts`, checked by `scripts/express-build.ts`, tested in
`story-shapes.test.ts`. Full method: `docs/STORY_SHAPES.md`.

1. **Declare the shape.** `story_shape` is one of rags_to_riches, man_in_hole, cinderella, hamlet, icarus,
   oedipus, tragedy. Hamlet (the event is neither good nor bad, reframed) is the Stoic signature.
2. **Map fortune per segment.** `beat_map` gives each segment a fortune from -5 to +5 and a plain beat. The
   build reads the shape from the numbers and fails if it does not match. Fortune is how well things go;
   rule 35's pacing map is how hard the picture moves. Plan both.
3. **But or therefore, never "and then".** Every beat after the hook names its `link`.
4. **Rotate.** Never the shape of the reel posted just before; no shape more than twice in any five.
   The back-reading of 023 to 036 found 10 of 14 were man_in_hole, so 037 may not be one.
5. **Start in the viewer's life, end above the hook.** Dark-ending shapes give `dark_end_reason`.

Added 2026-12-23, binding from engine 044 (posted 038):

6. **Name the obstacle.** `obstacle` says what stands between the figure and what they want. It has to be
   something the camera can see.
7. **Turn once, in one instant.** `turn_moment` names the segment and the moment something changes. The other
   shots exist to set it up or pay it off. It is the viewer's kind of moment, never the creator's story.
8. **Let the viewer know first (optional).** `viewer_knows_first` shows a danger before the figure meets it, to
   hold a valley. Use it when the story has a danger, never as a formula.
9. **Cut what the picture already says.** Before the script goes to Gemini, run the iceberg cut
   (`.claude/skills/hook-lab/` section 12). Rule 38 still wins: a cold viewer must be able to follow.

Run `npm run story:shapes` to see every reel's shape and which shapes are open next.

## Rule 40: a second check on everything that ships

Owner asked 2026-12-19. Before a finished workbook, printable, document or cover goes to print, an upload
or a listing, Claude double-checks it in the owner's ChatGPT project "NDCH Publication Quality Inspection
Instructions" (links and steps in `docs/SECOND_CHECK_GPT.md`). Claude's own gates run first; the GPT is a
second opinion. Claude triages every finding against the real files (fixed, or rejected with the rule or
approval that overrides it) and reports the round to the owner. Videos keep rule 36 (`gemini-review`).

## Rule 41: fix a broken beat with a pickup, never a full reroll

Owner asked 2026-12-20, from a chase.h.ai carousel (a 3-second pickup patched a reveal that landed too
early, for 3 credits). When a finished cut is right except for one stretch (a reveal too early, a hand or
face glitch, a prop that pops), replace only that stretch. Method and commands: `docs/PICKUP_LANE.md`.
Code: `lib/pickup.ts`, `scripts/pickup.ts` (`npm run pickup`), tested in `pickup.test.ts`.

1. **Pickup first.** A stretch of up to 6 s gets a pickup; regenerating a whole clip or reel over it needs
   a reason (the shot itself is wrong, or the stretch is longer than 6 s).
2. **Start on the cut's own frame.** `npm run pickup -- plan` pulls the cut's frame just before the beat
   (`first.png`) and just after it (`last.png`). Every pickup starts on `first.png`, and ends on `last.png`
   wherever the route can pin it.
3. **Cheapest route that holds the look.** Code shots are re-rendered in code; then the free lane (Wan
   2.2 I2V); Runway only with the owner's yes, the exact prompt shown first.
4. **The soundtrack does not move.** The splice copies the cut's audio bit for bit, so voice, music,
   captions and the loop seam stay where they were.
5. **The joins are checked.** `npm run pickup -- splice` fails on a changed length, touched audio, or a
   join below SSIM 0.7. Then the whole reel goes through rules 36 and 37 again before release.
6. **The agent runs it.** Whichever AI is working the render (Claude, Claude Duet, Codex, Astra, Dot)
   runs steps 1 to 5 on its own when a finding points at one stretch, and tells the owner after, in one
   line: the window, the route, the cost, the join scores. The owner is asked only before a paid route.
   The playbook, with the report format, is in `docs/PICKUP_LANE.md` under "For agents".

## Rule 42: Gemini sees the plan before anything is built

Owner asked 2026-12-22: "present the concept to gemini first then create around its suggestions ... because after
that creation its too late." 034, 035 and 037 scored 7.0, 7.5 and 7.5 as finished files. Story was 8.5 to 9 on all
three; picture and pace cost them, and those are set once clips exist. Binding from engine 044 (posted 038),
enforced by `scripts/express-build.ts` before any clip is made. Method: `docs/PLAN_REVIEW.md`.

1. **Concept first.** The written plan goes to Gemini before stills: hook, shots, timing, story, picture risks.
2. **Board second.** The approved stills, timed as an animatic, go to Gemini before clips.
   Before it goes, the seed names `viewer.feel` (the one thing a stranger should feel), `viewer.want` (what the
   figure on screen wants) and `viewer.stake` (what they lose if they fail). Gemini also runs the **guess test**: from
   the first line and frame alone, a stranger should half-guess where it is going. No guess is too vague; certain
   gives it away.
3. **9 or better, no open blocker, 3 rounds at most** at each stage. After round 3 the owner decides.
4. **Build around the notes, inside the house rules.** Triage every note: used, or rejected with the hub rule that
   overrides it. Hub rules and the owner's idea win over Gemini.
5. **A pass belongs to one version of the plan.** `review:plan` prints the plan's fingerprint (`plan_sha256`); the
   build stops if the plan changed after it passed. Review it again, or say what changed in `changed_since`.
6. **The finished file is still reviewed** (rules 36 and 37). A 9 on the plan is a better start, not a 9 on the reel.

## Rule 43: direct the cut, and never the same way twice in a row

Owner asked 2026-12-22, after the 034 and 035 re-cuts: "I don't want this Reels to look the exact same, but I think the
strategy is intelligent ... diversity in that relevant strategy is, I think, the key here." Binding from engine 044
(posted 038). Method and menu: `docs/DIRECTING.md`. Code: `lib/directing.ts`, `scripts/direct.py`.

1. **One directing idea per reel, taken from its script** (`directing.signature`, with `because`).
2. **It can't repeat within four reels**, and neighbours share at most two moves. The build checks both.
3. **It lands on named words, one to three times.** `echo_light` may land more often: there the light is the camera.
4. **Run the darkness check on the clips first.** Three of 036's five clips were too dark to see on a phone, and nobody had caught it.
5. **Open the original takes before calling footage weak** or paying for more.

## Rule 44: always ask what makes it a 9

Owner asked 2026-12-29, after 024 FRAMES came back at 7.3 and 7.4 with a list of faults and no route up: "always ask
how to bring it to a 9." A list of faults is not a plan for a 9. Binding on every review by Gemini, ChatGPT Astra or
the owner's GPTs: plans, finished videos, covers, symbols, copy.

1. **Ask it every round,** in these words: "What makes it a 9? Give the shortest list of changes, most important
   first, with the points each adds, and say if it can be done with what we have or needs something new."
2. **No answer, not a finished review.** Below 9 with nothing on that list: ask again before fixing anything.
   `npm run review:gemini` asks it by itself (`to_nine`) and says so in the report when the answer is missing.
3. **Fix from the top of that list,** then the smaller findings. Hub rules and the owner's idea still win.
4. **Tell the owner the route.** Anything shown to him below 9 carries its score, what would make it a 9, and
   whether that needs his yes (a paid shot) or is already being done.
5. **The caps stay.** Three rounds, then he decides, with the route to a 9 in front of him. Never report a 9 nobody gave.
6. **Every remake also gets the free 10 question** (owner, 2027-01-01): "what could we do for free to make this a 10 and
   highly viral?" `npm run review:ten` prints it in full. Gemini and Astra, one reel per fresh chat, answers and what we did
   about them in `docs/FREE_TEN.md`. Report the honest ceiling it gives, even when it is under a 10.

## Rule 45: a comparison counts only when it is run both ways round

Owner asked 2026-12-30: "make that a rule thats in github so we understand that indefinitely and we will test to see if
it stabilizes." Two cuts of one film were shown side by side, in fresh chats with neutral names. Gemini 4 Neon, asked
loosely, changed its winner when the same two files were swapped, and one unchanged file scored from 6.5 to 8.3 in one
evening. Asked with the standard wording, Gemini and ChatGPT Astra 6.3 both named the same winner every time, both ways
round. Binding on every reviewer and everything compared: cuts, covers, hooks, titles, copy.

1. **Use the standard wording:** `npm run review:compare -- --prompt`. It makes the reviewer say whether it heard the
   sound and how many frames it sampled, lets it call a tie, and never says which cut is newer. If the first line does
   not confirm the sound and the frames, throw the answer away.
2. **Run it twice, order swapped,** each time in a fresh chat with neutral file names.
3. **A win is every run naming the same cut, both ways round, with an average lead of 0.3 or more.** Anything else is
   a tie. `npm run review:compare` works it out.
4. **On a tie, choose on facts:** the frames, the sound meter, the gates, then the owner's eye. Tell him it was a tie.
5. **Two scores from two separate chats can't be compared.** Never report "it went from 7 to 8" that way. Put the old
   and the new side by side.
6. **Notes over numbers.** Check each note against the file, fix the true ones, log the false ones.
7. **For a choice that matters, ask both Gemini and Astra.** Agreement between them is the strongest answer we have.
8. **Log it** in `reviews/order-test/log.json`, and test the reviewers again when either changes version and at least
   once a quarter. After three tests in a row where the order changed nothing, the owner can drop the swap for that
   reviewer. Results so far: `docs/REVIEWER_STABILITY.md`.

## Rule 46: no film flashes more than three times in a second

The owner's standing rule is no flashing that could set off a seizure. On 2026-12-31 it became a measurement, because
three reviews and the owner's own eye had passed two films that broke it: a deck of pages turning (4.5 a second) and an
eraser going back and forth over white paper (7 a second). Neither looks like a strobe. Both count as flashing.

1. **Run `npm run flash:check -- <film.mp4>` on the finished file** before it is shown, reviewed or scheduled. The limit
   is WCAG 2.3.1: three flashes in any one second. It prints the seconds to fix.
2. **Slow the thing down or make it smaller in the frame.** Don't hide it with a darker grade.
3. **Watch for:** cuts traded back and forth between light and dark, pages, blades, wheels and spokes crossing a bright
   ground, a hand working fast over paper, lightning, lamps that fail.
4. **Saturated red still needs an eye.** The check leaves out the separate red-flash rule, so flashing red is out, full stop.

## Rule 47: the story passes on paper before anything is built, in every series

Owner asked 2027-01-01, about NIGHT SHIFT and THE NEGATIVE: "they are beautiful ... but the stories have no objective
convey no meaning", and "run your ideas there before creating from now on." Rule 42 already asked for this on reels.
MECHANICA was built without it. Shown untitled, its ten films scored 2.0 to 4.5 for story with Gemini and 3.2 to 7.5
with Astra, after days of passing "is this cut better than the last one?" Binding on every film, reel and cover idea
from 2027-01-01: MECHANICA, MOTICLIPS, FREQ, REALMS, B line videos. Record: `docs/MECHANICA_STORIES.md`.

1. **Five answers in plain words first.** Who is it? What do they want? What is in the way? What does it cost them?
   What changes, and what does it mean in one sentence? A blank answer means there is no story yet.
2. **Gemini and Astra both judge the written idea,** scoring story, meaning and emotion. Build only when the average of
   both is 8.5 or better and neither says to drop it. Otherwise rewrite, or bring it to the owner with both scores.
3. **Ask each judge for its own version.** Take the better beat, whoever wrote it.
4. **A person, not a mechanism.** If the hands, the paper or the machine is the main character, start again.
5. **The one who is helped sees it and gives something back.** It is the strongest pattern the ten rewrites turned up.
   Use it where it fits, not every time.
6. **Blind test the finished film.** Untitled, no explanation: "What happened? Who wants what? What does it cost? What
   does it mean?" If the stranger has to invent it, it is not there. This comes before any comparison (rule 45).
7. **Faces carry the turn.** At least one close shot where the feeling changes on a readable face.
