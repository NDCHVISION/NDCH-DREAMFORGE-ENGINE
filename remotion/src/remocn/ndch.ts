import { linearTiming, type TransitionPresentation } from '@remotion/transitions';
import { theme } from '../theme';
import { focusPull } from './transitions/focus-pull';
import { irisWipe } from './transitions/iris-wipe';
import { lightLeak } from './transitions/light-leak';
import { pushThrough } from './transitions/push-through';
import { whipPan } from './transitions/whip-pan';
import { zoomBlur } from './transitions/zoom-blur';

// remocn transitions held to NDCH's TRANSITIONS.md: 0.5 to 0.8 s, chosen for the moment, never full black,
// never a flash of flat colour. Use these names in Remotion compositions (REALMS, FREQ, cards, Shorts hooks)
// instead of calling the vendored presentations with their upstream defaults.
//
//   whip-pan      the camera snaps to the next thing: a turn of the head, a race, a decision made
//   push-through  forward into the next shot: walking in, a door, a cave mouth, the next level of a climb
//   focus-pull    attention moves from one thing to another: a face to a hand, the past to the present
//   zoom-blur     a beat lands and the world shifts: impact, waking, the chorus arriving
//   light-leak    warm light carries us over: sunrise, a forge, a memory. Kept below a blow-out.
//   iris          a world opens or closes on one point (rhyme it: the iris that opens a story closes it)
//
// The ffmpeg Express pipeline has its own xfade set (scripts/express-build.ts); these are for Remotion only.

export const NDCH_REMOCN = ['whip-pan', 'push-through', 'focus-pull', 'zoom-blur', 'light-leak', 'iris'] as const;
export type NdchRemocn = (typeof NDCH_REMOCN)[number];

export const MIN_SECS = 0.5;
export const MAX_SECS = 0.8;

type Dir = 'left' | 'right' | 'up' | 'down';
export interface NdchRemocnOptions {
  /** Seconds, clamped to 0.5 to 0.8. Default 0.6. */
  secs?: number;
  /** whip-pan: the way the camera travels. Follow the motion in frame. */
  direction?: Dir;
  /** iris: where the iris closes and opens, 0 to 1. */
  center?: [number, number];
  /** light-leak: edge the light drifts in from. */
  origin?: 'left' | 'right' | 'top' | 'bottom';
}

/** Light-leak strength: keeps the cut's cream peak around a third, so the frame never flashes flat. */
export const LIGHT_LEAK_INTENSITY = 0.35;

export function ndchTransition(name: NdchRemocn, fps: number, o: NdchRemocnOptions = {}) {
  const secs = Math.min(MAX_SECS, Math.max(MIN_SECS, o.secs ?? 0.6));
  const timing = linearTiming({ durationInFrames: Math.round(secs * fps), easing: theme.ease.inOut });
  // The upstream presentations each have their own props type; they all plug into <TransitionSeries.Transition>.
  let presentation: TransitionPresentation<Record<string, unknown>>;
  switch (name) {
    case 'whip-pan':
      presentation = whipPan({ direction: o.direction ?? 'left', blur: 24 }) as never;
      break;
    case 'push-through':
      presentation = pushThrough({ zoom: 2.0, blur: 12 }) as never;
      break;
    case 'focus-pull':
      presentation = focusPull({ blur: 16 }) as never;
      break;
    case 'zoom-blur':
      presentation = zoomBlur({ blur: 16 }) as never;
      break;
    case 'light-leak':
      presentation = lightLeak({
        // NDCH gold and ember, warmest first; the last is the blow-out tint, cream rather than white.
        colors: [theme.colors.goldDeep, '#C2562A', theme.colors.gold, theme.colors.text],
        origin: o.origin ?? 'left',
        intensity: LIGHT_LEAK_INTENSITY,
      }) as never;
      break;
    case 'iris':
      presentation = irisWipe({
        color: theme.colors.bg, // near-black, never #000
        centerX: o.center?.[0] ?? 0.5,
        centerY: o.center?.[1] ?? 0.5,
        holdRadius: 12,
      }) as never;
      break;
  }
  return { presentation, timing };
}
