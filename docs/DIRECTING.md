# Directing the cut (DIRECTION.md rule 43)

The clips are raw material. What made 034 and 035 work was the direction added after: moves timed to the words.
The method stays. The idea changes every time.

## The method

1. **Read the script and find the one idea.** What does this reel do that no other does? A heart, a wave, a click in the dark.
2. **Pick a signature** that acts it out (table below). It can't be one used by the last four reels.
3. **Choose the words it lands on.** One to three moments. If it is everywhere, it is wallpaper.
4. **Add quiet support.** Two or three other moves, no more than two shared with the reel before.
5. **Look before cutting:** `python3 scripts/direct.py dark <clips>`. Anything dark for 2 s or more is a blank screen on a phone.
6. **Go back to the original takes** if a clip is weak. 035's gold wave and 036's whole cave were already on the releases, unused.

| Signature | What it does | Fits a script about |
| --- | --- | --- |
| heartbeat (034) | The frame swells like a pulse | Being alive, fear, waiting |
| impact (035) | Force lands on a hit, then lets go | Pressure, resistance |
| echo_light (036) | Camera still; each sound lights the place | Not knowing, finding a way |
| slow_break | One long approach, one hard change | Patience, a decision |
| reveal | A detail opens into the whole | Being wrong, perspective |
| weight | The frame drops with each step or lift | Effort, burden |
| sideways | The frame travels with the story | Leaving, time passing |
| unsteady | The horizon tilts, then levels | Doubt, losing footing |
| dying_light | A light struggles, fails or returns | Loss, endurance |
| still_witness | Nothing moves but one thing | Discipline, grief |

A script may need something not listed. Add it to `lib/directing.ts` with its move; new ideas are the point.

## Use it

Put it in the seed. The build refuses a reel from engine 044 on without it, and Gemini sees it in the plan review (rule 42).

```json
"directing": {
  "signature": "unsteady",
  "because": "the rope line is about losing your footing",
  "moves": ["sway", "step_in"],
  "moments": [{ "on": "You let go.", "what": "the horizon tips, then holds" }]
}
```

Render the moves on clean picture, then add captions so they never scale: `python3 scripts/direct.py render plan.json out.mp4`.
Example plan: `reels/express/recuts/036_SOUNDING/motion_test_plan.json`. When the cut is final, add the reel to `config/directing/history.json`.

`snap_wide` (cut back to the full frame) and `hold` (no move) need no entry in the plan: they are what is left when no camera move is active.
Zooms past about 1.6x go soft on 720p sources; dark or grainy shots hide it better than bright ones.
