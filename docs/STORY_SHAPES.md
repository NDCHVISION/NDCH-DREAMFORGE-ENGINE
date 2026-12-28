# Story shapes (DIRECTION.md rule 39)

Owner asked 2026-12-19, after a Tuan Le post on X with Kurt Vonnegut's "shapes of stories" lecture
(x.com/tuanle/status/2133998570013594029) and the article it quotes, "A Masterclass On The Psychology
Behind Addictive Storytelling" (x.com/tuanle/status/2127094045239566601). The aim: more relatable
storytelling. Code: `lib/story-shapes.ts`, checked by `scripts/express-build.ts`, tested in
`story-shapes.test.ts`, reported by `npm run story:shapes`.

## The idea

Vonnegut drew stories on a chalkboard. The vertical axis is fortune: good luck at the top, ill luck
at the bottom. The horizontal axis is time, from beginning to end. Every story is a line across that
grid, and the line's shape, not its subject, is what an audience feels.

Reagan, Mitchell, Kiley, Danforth and Dodds tested this on 1,300+ novels (EPJ Data Science 5:31,
2016) and found six core arcs. NDCH adds Vonnegut's own flat Hamlet line.

| Shape | Line | In a 5-segment reel (hook, build, pivot, resolution, close) |
| --- | --- | --- |
| `rags_to_riches` | rise | starts low, climbs the whole way |
| `man_in_hole` | fall, rise | ordinary, the hit, the bottom, the climb out, higher than the start |
| `cinderella` | rise, fall, rise | a small win, the midnight crash, the bigger rise |
| `hamlet` | flat, reframed | an event the viewer reads as a fall, then learns it was neither good nor bad. The Stoic move; NDCH's signature shape |
| `icarus` | rise, fall | success, then the cost. Needs `dark_end_reason` |
| `oedipus` | fall, rise, fall | the hit, the false recovery, the real one. Needs `dark_end_reason` |
| `tragedy` | fall | Vonnegut's Kafka line. Use rarely. Needs `dark_end_reason` |

Fortune is not energy. Rule 35's peaks and valleys are how hard the picture moves; the shape is how
well things are going for the person on screen, or for the viewer the line speaks to. A man_in_hole
reel still opens on a motion peak while fortune is at its first dip.

## What the back-reading found (023 to 036)

`config/story-shapes/history.json` reads each posted reel's shape from its seed's `emotional_arc`.
These are readings, not measurements, and `npm run story:shapes` prints them.

- **10 of 14 reels are man_in_hole.** 3 are rags_to_riches, 1 (029 PRESENCE) is cinderella.
  Hamlet, icarus, oedipus and tragedy have never been used.
- Runs of the same shape: 030, 031, 032 and 034, 035, 036. To a follower they can feel like one
  reel with new pictures, even when the themes differ.
- Under this rule, 036 SOUNDING would have been blocked (third man_in_hole in a row). It was drafted
  before the rule and keeps its plan.
- **Next reel (posted 037, engine 043): man_in_hole is blocked.** Open: hamlet (never used, the most
  on-brand), cinderella, rags_to_riches, and the dark-ending shapes with a reason.

## The seed fields (required from engine 043)

```json
"story_shape": "cinderella",
"beat_map": {
  "hook":         { "fortune": -2, "beat": "you stop at the door you said you'd open" },
  "build":        { "fortune":  1, "beat": "one small step through it", "link": "but" },
  "pivot":        { "fortune": -3, "beat": "the first real setback lands", "link": "but" },
  "resolution":   { "fortune":  1, "beat": "the setback was the training", "link": "therefore" },
  "mobius_close": { "fortune":  4, "beat": "you go again, stronger", "link": "therefore" }
}
```

- `fortune`: -5 (worst) to +5 (best), one per segment. The build reads the shape from these numbers
  (steps smaller than 1 count as level; a range of 2 or less reads as hamlet) and fails if it does
  not match `story_shape`.
- `link`: how the beat joins the one before. Only `but` or `therefore`, never "and then" (Trey Parker
  and Matt Stone's rule). A beat that can only follow with "and then" is cut or rewritten.
- `reframe: true` on one beat of a hamlet reel: where the bad news turns out to be neither.
- `dark_end_reason` for icarus, oedipus, tragedy: what the viewer is handed instead of the rise.

## Rotation

- Never the same shape as the reel posted just before.
- No shape more than 2 times in any 5 consecutive reels.

## Relatable comes from where the line starts

Vonnegut's stories open on ordinary people with ordinary luck. For NDCH:

1. **Start the line in the viewer's life**, slightly above or below neutral, mid-moment (rule 35's
   lived moment, hook-lab's mirror check). Never the creator's story (universal viewer rule).
2. **Set the line before the prompts.** Write the beat map first, then the narration, then the
   visuals. Each visual shows its beat's fortune; the pacing map shows its energy.
3. **The end card lands above the hook** on every non-dark shape. That gap is the payoff.

## Inside the shape: obstacle, turn, danger, iceberg (engine 044 on)

Owner asked 2026-12-23, after a reading list by @P2Pwriter (x.com/P2Pwriter/status/2135329761501344183). The
shape says how fortune moves. These say why anyone stays for it. Only what the hub lacked was taken.

```json
"obstacle": "the wind takes every plank he lays",
"turn_moment": { "segment": "pivot", "moment": "he stops looking back at the side he left" },
"viewer_knows_first": { "danger": "the rope behind him is fraying", "shown_in": "build", "lands_in": "resolution" }
```

| Field | Idea | Test |
| --- | --- | --- |
| `obstacle` | Aaron Sorkin's intention and obstacle: somebody wants something, something is in the way | Mute the reel. Can you point at the obstacle? The want itself is `viewer.want` (rule 42) |
| `turn_moment` | Matthew Dicks's five-second moment: a story is about one instant of change | Can you name the frame? In a hamlet reel it is the reframe beat |
| `viewer_knows_first` (optional) | Hitchcock's bomb under the table: a bomb nobody saw is a surprise; one the viewer saw is suspense | The danger lands in a later segment than the one that shows it |
| The iceberg cut (a script pass, not a field) | Hemingway: what is left out still carries weight | hook-lab section 12 |

**Suspense and rule 35 work together.** The hook still opens on the strongest image. The danger belongs in the
valley after it, where nothing else is holding the viewer.

**Multi-part series only:** end a part by closing its question and opening the next (the One Thousand and One
Nights cliffhanger). Never on a reel: a reel stands alone and loops.

**Left out on purpose:** the hero's journey, Harmon's circle, Save the Cat, Freytag and Booker's seven plots. They
are more plot maps on top of the shapes, and stacking maps makes reels alike.

**Does it help?** Compare average percent watched on posted 038, 039 and 040 with 034 to 037
(`posts/instagram/REEL_STATS.md`). Three reels are a hint, not proof. If the number has not moved, take the
fields back out.

## Tuan Le's five steps, mapped to the hub

The article's frame, paraphrased, and where each step already lives:

| Step | His point | Hub |
| --- | --- | --- |
| Stop | A familiar format stops the thumb (Zajonc's mere exposure effect); a broken prediction keeps it (predictive processing, Will Storr) | rule 35, hook-lab section 1. A shape is a familiar format; the pivot is the broken prediction |
| Stay | Open a question in 2 s and hold the answer to the end (Loewenstein's information gap). Orient fast: where, who, what vibe, what to watch | hook-lab section 2; the close answers the hook's question |
| Feel | Words people can picture; make it about the viewer, not the product (narrative transportation, Green and Brock; means-end chains) | rule 38, the universal viewer rule |
| Finish | Pay off everything shown (Chekhov's gun). Every frame gives new information. Beats join with but or therefore | rule 39 `link`; rule 35 pattern breaks |
| Send | People share what makes them look good (Berger's social currency): retellable in one sentence, a high-energy emotion | hook-lab send test |

New from the article for NDCH: the "and then" ban, and asking of every close what the person who
shares the reel gets to say about themselves.
