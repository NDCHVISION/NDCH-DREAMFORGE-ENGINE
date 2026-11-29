import { beatAt, boundaries, envAt, kindOf, lerp, sectionIndexAt, smooth, type Kind } from './lib';
import type { SongData } from './types';

// What the world looks like in each kind of section. Every value is 0..1 unless noted; the template blends
// between them at each section's change, so the picture evolves with the song instead of cutting.
export type SceneState = {
  dawn: number; // sun height and sky warmth
  zoom: number; // camera scale (1 = wide)
  pan: number; // lateral camera drift, -1..1
  rays: number; // light rays from the sun
  motes: number; // dust and pollen in the light (can exceed 1)
  path: number; // the road of light
  sat: number; // saturation multiplier
  vignette: number;
  birds: number;
};

const BASE: Record<Kind, SceneState> = {
  intro: { dawn: 0.06, zoom: 1.0, pan: -0.2, rays: 0.05, motes: 0.3, path: 0.0, sat: 0.85, vignette: 0.55, birds: 1 },
  verse: { dawn: 0.22, zoom: 1.03, pan: 0.0, rays: 0.15, motes: 0.45, path: 0.2, sat: 0.95, vignette: 0.45, birds: 0.3 },
  pre: { dawn: 0.36, zoom: 1.07, pan: 0.1, rays: 0.3, motes: 0.6, path: 1, sat: 1.0, vignette: 0.4, birds: 0 },
  chorus: { dawn: 0.62, zoom: 1.1, pan: 0.0, rays: 0.9, motes: 1.0, path: 1, sat: 1.08, vignette: 0.3, birds: 0 },
  break: { dawn: 0.56, zoom: 1.03, pan: 0.45, rays: 0.4, motes: 0.75, path: 0.5, sat: 1.0, vignette: 0.4, birds: 0.6 },
  bridge: { dawn: 0.42, zoom: 1.16, pan: 0.0, rays: 0.12, motes: 0.25, path: 0.35, sat: 0.72, vignette: 0.72, birds: 0 },
  final: { dawn: 0.94, zoom: 1.12, pan: 0.0, rays: 1.0, motes: 1.25, path: 1, sat: 1.12, vignette: 0.24, birds: 0 },
  outro: { dawn: 1.0, zoom: 1.02, pan: -0.15, rays: 0.45, motes: 0.5, path: 0.6, sat: 1.0, vignette: 0.42, birds: 1 },
};

// The lighthouse world reads the same fields differently (see Lighthouse.tsx): dawn is the lamp, rays the beam,
// path its reflection, motes the spray, birds the stars. The lamp stays dark until the first chorus lights it;
// LIT is the verse and pre-chorus once it has been lit.
const LIGHTHOUSE: Record<Kind, SceneState> = {
  intro: { dawn: 0.0, zoom: 1.0, pan: -0.15, rays: 0, motes: 0.3, path: 0, sat: 0.9, vignette: 0.55, birds: 1 },
  verse: { dawn: 0.0, zoom: 1.03, pan: 0.0, rays: 0, motes: 0.45, path: 0, sat: 0.92, vignette: 0.5, birds: 0.9 },
  pre: { dawn: 0.2, zoom: 1.07, pan: 0.05, rays: 0, motes: 0.55, path: 0.3, sat: 0.95, vignette: 0.46, birds: 0.8 },
  chorus: { dawn: 1.0, zoom: 1.08, pan: 0.0, rays: 0.75, motes: 0.9, path: 1, sat: 1.05, vignette: 0.36, birds: 0.6 },
  break: { dawn: 0.7, zoom: 1.03, pan: 0.3, rays: 0.3, motes: 0.6, path: 0.6, sat: 1.0, vignette: 0.45, birds: 0.8 },
  bridge: { dawn: 0.85, zoom: 1.85, pan: 0.0, rays: 0.12, motes: 0.15, path: 0.6, sat: 0.82, vignette: 0.68, birds: 0.4 },
  final: { dawn: 1.0, zoom: 1.06, pan: 0.0, rays: 1.0, motes: 1.2, path: 1, sat: 1.1, vignette: 0.3, birds: 0.5 },
  outro: { dawn: 0.9, zoom: 1.0, pan: -0.1, rays: 0, motes: 0.35, path: 0.8, sat: 0.95, vignette: 0.5, birds: 1 },
};
const LIT: Partial<Record<Kind, SceneState>> = {
  verse: { dawn: 0.55, zoom: 1.03, pan: 0.0, rays: 0.25, motes: 0.5, path: 0.55, sat: 0.95, vignette: 0.46, birds: 0.8 },
  pre: { dawn: 0.75, zoom: 1.12, pan: 0.05, rays: 0.4, motes: 0.65, path: 0.7, sat: 1.0, vignette: 0.42, birds: 0.7 },
};

// Transitions chosen for each moment (0.5 to 0.8 s, per TRANSITIONS.md), keyed by the kind being entered.
export type TransitionKind = 'dawn-breath' | 'road-light' | 'sunburst' | 'ink-wash' | 'drift' | 'breath-out' | 'impact' | 'settle';
export const TRANSITION: Record<Kind, { kind: TransitionKind; dur: number }> = {
  intro: { kind: 'dawn-breath', dur: 0.8 },
  verse: { kind: 'ink-wash', dur: 0.8 },
  pre: { kind: 'road-light', dur: 0.7 },
  chorus: { kind: 'sunburst', dur: 0.6 },
  break: { kind: 'drift', dur: 0.8 },
  bridge: { kind: 'breath-out', dur: 0.8 },
  final: { kind: 'impact', dur: 0.5 },
  outro: { kind: 'settle', dur: 0.8 },
};

export type Timeline = {
  bounds: number[];
  kinds: Kind[];
  states: SceneState[];
  transitions: { at: number; kind: TransitionKind; dur: number; from: Kind; to: Kind }[];
};

export const buildTimeline = (song: SongData): Timeline => {
  const bounds = boundaries(song);
  const kinds = song.sections.map(kindOf);
  const n = song.sections.length;
  const lighthouse = song.realm.world === 'lighthouse';
  const firstChorus = kinds.findIndex((k) => k === 'chorus' || k === 'final');
  const states = kinds.map((k, i) => {
    if (lighthouse) return { ...((firstChorus >= 0 && i > firstChorus && LIT[k]) || LIGHTHOUSE[k]) };
    const s = { ...BASE[k] };
    // Later verses and breaks sit higher in the morning than earlier ones.
    if (k === 'verse' || k === 'pre' || k === 'break') s.dawn = Math.min(0.9, s.dawn + 0.3 * (i / n));
    return s;
  });
  const transitions = kinds.slice(1).map((k, j) => {
    const from = kinds[j];
    // A verse that follows the opening keeps the gentler dawn breath; later verses get the ink wash.
    const pick = k === 'verse' && from === 'intro' ? TRANSITION.intro : TRANSITION[k];
    return { at: bounds[j + 1], kind: pick.kind, dur: pick.dur, from, to: k };
  });
  return { bounds, kinds, states, transitions };
};

const blend = (a: SceneState, b: SceneState, w: number): SceneState => {
  const out = {} as SceneState;
  (Object.keys(a) as (keyof SceneState)[]).forEach((k) => (out[k] = lerp(a[k], b[k], w)));
  return out;
};

export type Live = SceneState & {
  kind: Kind;
  section: number;
  sectionStart: number;
  t: number;
  beat: ReturnType<typeof beatAt>;
  low: number;
  high: number;
  full: number;
  punch: number; // extra zoom from an impact
  beatsIn: number; // beats since this section's change
  stepsIn: number; // accents since this section's change (road steps lit in a pre-chorus)
  acc: number; // 0..1 accent pulse on the hits this realm answers (see Look.accents)
};

// The world's state at song time t.
export const sceneAt = (song: SongData, tl: Timeline, t: number): Live => {
  const i = sectionIndexAt(tl.bounds, t);
  let state = tl.states[i];
  // Ease into the next section across its transition window, centred on the boundary.
  const next = i + 1 < tl.states.length ? tl.transitions[i] : undefined;
  const cur = i > 0 ? tl.transitions[i - 1] : undefined;
  if (cur && t < cur.at + cur.dur / 2) {
    const w = cur.kind === 'impact' ? 1 : smooth((t - (cur.at - cur.dur / 2)) / cur.dur);
    state = blend(tl.states[i - 1], tl.states[i], w);
  } else if (next && t > next.at - next.dur / 2 && next.kind !== 'impact') {
    const w = smooth((t - (next.at - next.dur / 2)) / next.dur);
    state = blend(tl.states[i], tl.states[i + 1], w);
  }
  // Slow drift inside a section so long held shots keep breathing.
  const inSec = t - tl.bounds[i];
  const look = song.realm.look ?? {};
  const dr = look.drift ?? 1;
  const drift = { ...state, zoom: state.zoom + 0.012 * dr * Math.sin(inSec * 0.11), pan: state.pan + 0.08 * dr * Math.sin(t * 0.05) };
  const beat = beatAt(song, t);
  // Beat sync used sparingly: by default the light answers bar downbeats, and big changes land on section changes.
  const mode = look.accents ?? 'downbeats';
  const acc = (mode === 'beats' || (mode === 'downbeats' && beat.down) ? beat.pulse : 0) * (look.accentStrength ?? 1);
  const beatsIn = song.beats.filter((b) => b >= tl.bounds[i] - 0.05 && b <= t).length;
  const barsIn = song.downbeats.filter((b) => b >= tl.bounds[i] - 0.05 && b <= t).length;
  const impact = cur && cur.kind === 'impact' && t >= cur.at ? Math.exp(-(t - cur.at) / 0.35) : 0;
  return {
    ...drift,
    kind: tl.kinds[i],
    section: i,
    sectionStart: tl.bounds[i],
    t,
    beat,
    low: envAt(song, 'low', t),
    high: envAt(song, 'high', t),
    full: envAt(song, 'full', t),
    punch: 0.06 * impact,
    beatsIn,
    stepsIn: mode === 'beats' ? beatsIn : mode === 'downbeats' ? barsIn : 99,
    acc,
  };
};
