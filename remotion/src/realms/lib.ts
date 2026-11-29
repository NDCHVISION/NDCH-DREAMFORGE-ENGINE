import type { Section, SongData } from './types';

export const clamp01 = (v: number) => Math.max(0, Math.min(1, v));
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const smooth = (t: number) => {
  const x = clamp01(t);
  return x * x * (3 - 2 * x);
};
export const easeOut = (t: number) => 1 - Math.pow(1 - clamp01(t), 3);

// Seeded, deterministic randomness: every frame is a pure function of song time.
export const rand = (seed: number) => {
  const x = Math.sin(seed * 12.9898 + 78.233) * 43758.5453;
  return x - Math.floor(x);
};
export const noise1 = (x: number, seed: number) => {
  const i = Math.floor(x);
  const f = x - i;
  const a = rand(i + seed * 101);
  const b = rand(i + 1 + seed * 101);
  return lerp(a, b, f * f * (3 - 2 * f));
};
export const fbm = (x: number, seed: number) =>
  noise1(x, seed) * 0.55 + noise1(x * 2.1, seed + 7) * 0.28 + noise1(x * 4.3, seed + 13) * 0.17;

const hex = (c: string) => {
  const h = c.replace('#', '');
  return [0, 2, 4].map((i) => parseInt(h.slice(i, i + 2), 16));
};
export const mix = (a: string, b: string, t: number) => {
  const [r1, g1, b1] = hex(a);
  const [r2, g2, b2] = hex(b);
  const k = clamp01(t);
  const to = (v: number) => Math.round(v).toString(16).padStart(2, '0');
  return `#${to(lerp(r1, r2, k))}${to(lerp(g1, g2, k))}${to(lerp(b1, b2, k))}`;
};
export const rgba = (c: string, a: number) => {
  const [r, g, b] = hex(c);
  return `rgba(${r},${g},${b},${clamp01(a).toFixed(3)})`;
};

// Loudness bands at song time t (frames at song.fps).
export const envAt = (song: SongData, band: 'full' | 'low' | 'high', t: number) => {
  const arr = song.env[band];
  const f = t * song.fps;
  const i = Math.max(0, Math.min(arr.length - 1, Math.floor(f)));
  const j = Math.min(arr.length - 1, i + 1);
  return lerp(arr[i], arr[j], f - i);
};

// Time since the last beat and whether it was a downbeat. Pulse decays from 1 over ~0.2 s.
export const beatAt = (song: SongData, t: number) => {
  const beats = song.beats;
  let lo = 0;
  let hi = beats.length - 1;
  if (t < beats[0]) return { index: -1, since: 99, pulse: 0, down: false };
  while (lo < hi) {
    const m = (lo + hi + 1) >> 1;
    if (beats[m] <= t) lo = m;
    else hi = m - 1;
  }
  const since = t - beats[lo];
  const down = song.downbeats.some((d) => Math.abs(d - beats[lo]) < 0.01);
  return { index: lo, since, pulse: Math.exp(-since / 0.2), down };
};

export type Kind = 'intro' | 'verse' | 'pre' | 'chorus' | 'break' | 'bridge' | 'final' | 'outro';
export const kindOf = (s: Section): Kind => {
  const n = s.name.toLowerCase();
  if (/final/.test(n) && /chorus/.test(n)) return 'final';
  if (/pre|build/.test(n)) return 'pre'; // a Build rises into the final chorus the way a pre-chorus does
  if (/chorus|hook/.test(n)) return 'chorus';
  if (/bridge/.test(n)) return 'bridge';
  if (/intro/.test(n)) return 'intro';
  if (/outro/.test(n)) return 'outro';
  if (/instrumental|break|interlude|solo/.test(n)) return 'break';
  return 'verse';
};

// The moment each section's scene change lands: the beat at or just before its first word, so a change
// never trails the line it introduces.
export const boundaries = (song: SongData) =>
  song.sections.map((s, i) => {
    if (i === 0) return 0;
    const before = song.beats.filter((b) => b <= s.start + 0.05 && b >= s.start - 0.45);
    return before.length ? before[before.length - 1] : s.start - 0.25;
  });

export const sectionIndexAt = (bounds: number[], t: number) => {
  let i = 0;
  while (i + 1 < bounds.length && bounds[i + 1] <= t) i++;
  return i;
};
