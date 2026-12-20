# remocn transitions (NDCH set)

Six transitions from remocn (MIT, see `SOURCE.md`), held to `TRANSITIONS.md`: 0.5 to 0.8 s, chosen for the moment, never full black, never a flash of flat colour. **Remotion only** (REALMS, FREQ cards, title cards, Shorts hooks). The Express reel pipeline is ffmpeg and keeps its own xfade set.

| Name | Use it when | Avoid |
| --- | --- | --- |
| `whip-pan` | the camera snaps to the next thing: a turn, a race, a decision | slow, reflective moments |
| `push-through` | moving forward into the next shot: a door, a cave mouth, the next step of a climb | going back in time |
| `focus-pull` | attention moves: a face to a hand, the past to the present | two shots with nothing in common |
| `zoom-blur` | a beat lands and the world shifts: impact, waking, the chorus | more than once per piece |
| `light-leak` | warm light carries the cut: sunrise, a forge, a memory | cold or night scenes |
| `iris` | a world opens or closes on one point; rhyme it (open and close the same way) | the middle of a scene |

```tsx
import { TransitionSeries } from '@remotion/transitions';
import { ndchTransition } from '../remocn/ndch';

const t = ndchTransition('push-through', fps, { secs: 0.6 });
<TransitionSeries.Transition presentation={t.presentation} timing={t.timing} />
```

Options: `secs` (clamped to 0.5 to 0.8), `direction` for `whip-pan` (follow the motion in frame), `center` for `iris`, `origin` for `light-leak`.

Preview all six: `npm run remocn:demo` (writes `out/remocn-demo.mp4`), or open `RemocnDemo` in the studio.

Three or more of the same transition in one piece reads as a template (TRANSITIONS.md). Mix these with the REALMS overlays in `realms/Transitions.tsx` and the shotcraft recipes.
