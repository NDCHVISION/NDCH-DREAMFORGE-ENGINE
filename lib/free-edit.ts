/**
 * Free edit lane (docs/FREE_EDIT.md): raw clips in, a finished 1080x1920 cut out, no timeline and no paid
 * tool. `plan` drafts an edit list (edit.json) the agent reads and corrects; `render` builds exactly that.
 *
 *   talking   someone speaks on camera: dead air, fillers and abandoned takes come out, picture and sound together
 *   montage   silent clips under a voiceover and/or a song: shots are placed on the lines (or the beats)
 *
 * This file is the pure part. scripts/free-edit.ts does the measuring and rendering.
 */
import { HOLD_MAX_SECS, STALL_MOTION_MAX } from './release-gate.ts';
import { READABLE_MAX_WORDS_PER_CUE } from './caption-law.ts';
import { PAUSE_BREAK_SECS } from './elevenlabs-alignment.ts';
import type { SubtitleCue } from './subtitles.ts';
import type { TransitionSpec } from './transitions.ts';

export interface Word { word: string; startSeconds: number; endSeconds: number }
export interface Segment {
  src: string;
  /** Seconds in the source clip. */
  in: number;
  out: number;
  /** 1 = full frame; 1.25 = punched in 25%. */
  zoom?: number;
  /** Slow push in over the shot, as a multiple of `zoom` by its end (1.1 = 10% closer). For shots that barely move. */
  push?: number;
  /** Point the crop stays on, 0 to 1 across and down. Default the centre, a little high (faces). */
  focus?: [number, number];
  text?: string;
}
export interface Dropped { src: string; in: number; out: number; reason: string; text?: string }
export interface EditList {
  id: string;
  kind: 'talking' | 'montage';
  fps: number;
  segments: Segment[];
  /** What the draft took out. Move an entry back into `segments` to restore it. */
  dropped: Dropped[];
  /** Same shape and rules as a reel seed's clip_transitions. Montage only: a blend would smear speech. */
  clip_transitions?: TransitionSpec[];
  voice?: { file: string; words: Word[] };
  music?: { file: string; startSecs?: number; gainDb?: number };
  /** `backing: "contact_shadow"` for films that are bright throughout (CAPTIONS.md). */
  captions: { enabled: boolean; words: Word[]; text: string; highlight: string; highlight_words: string[]; backing?: 'contact_shadow' };
}

export const FPS = 30;
export const WIDTH = 1080;
export const HEIGHT = 1920;
/** Silence longer than this between words is cut (talking). */
export const MAX_SPEECH_GAP_SECS = 0.45;
export const PAD_BEFORE_SECS = 0.08;
export const PAD_AFTER_SECS = 0.16;
/** Hides the jump where something was cut, and gives a long stretch a new size. */
export const TALKING_PUNCH = 1.25;
export const TALKING_PUSH = 1.05;
/** Two shots in a row from one clip need a clearly different size. At 1.28 the gate still read them as one shot (037 MAYBE trial). */
export const MONTAGE_PUNCH = 1.6;
export const MIN_SHOT_SECS = 1.2;
/** A picture this quiet gets a slow push in the draft, before the stall check has to catch it. */
export const QUIET_MOTION = STALL_MOTION_MAX * 1.5;
export const QUIET_PUSH = 1.12;
/** The cut ends this long after the last spoken word. */
export const VOICE_TAIL_SECS = 0.8;
/** Shot lengths vary around the target so the cut never settles into one pace (edit-flow). */
export const PACE = [0.8, 1.15, 0.9, 1.3, 0.75, 1.1];

const r3 = (n: number) => Math.round(n * 1000) / 1000;
export const snap = (secs: number, fps = FPS) => Math.round(secs * fps) / fps;
const key = (w: string) => w.toLowerCase().replace(/[^\p{L}\p{N}']/gu, '');
const FILLERS = new Set(['um', 'uh', 'umm', 'uhh', 'erm', 'er', 'hmm', 'mm', 'mhm']);
const endsSentence = (w: string) => /[.!?]["')\]]?$/.test(w);
const endsClause = (w: string) => /[.!?,;:]["')\]]?$/.test(w);
const say = (ws: Word[]) => ws.map((w) => w.word.trim()).join(' ');

// ---- talking ----

export function sentences(words: Word[]): Word[][] {
  const out: Word[][] = [];
  let cur: Word[] = [];
  words.forEach((w, i) => {
    cur.push(w);
    const next = words[i + 1];
    if (endsSentence(w.word) || !next || next.startSeconds - w.endSeconds > 1) { out.push(cur); cur = []; }
  });
  return out;
}

/**
 * True when `a` is an abandoned or repeated go at `b`: nearly all of a's words, in order, open b.
 * Lines that only share an opening ("You don't need luck. You don't need permission.") are kept.
 */
export function isRetake(a: Word[], b: Word[]): boolean {
  const x = a.map((w) => key(w.word)).filter(Boolean), y = b.map((w) => key(w.word)).filter(Boolean);
  if (x.length < 3 || y.length < x.length) return false;
  let same = 0;
  for (let i = 0; i < x.length; i++) if (x[i] === y[i]) same++;
  return same / x.length >= 0.85;
}

/** Breaks a stretch over the hold limit between words, at a clause end if one is near the middle. Nothing is lost. */
function splitLong(s: Segment, run: Word[]): Segment[] {
  if (s.out - s.in <= HOLD_MAX_SECS || run.length < 2) return [{ ...s, text: say(run) }];
  const mid = (s.in + s.out) / 2;
  const score = (i: number) => Math.abs(run[i].endSeconds - mid) - (endsClause(run[i].word) ? 0.8 : 0);
  let k = 0;
  for (let i = 1; i < run.length - 1; i++) if (score(i) < score(k)) k = i;
  const at = r3(snap((run[k].endSeconds + run[k + 1].startSeconds) / 2));
  if (at <= s.in || at >= s.out) return [{ ...s, text: say(run) }];
  return [...splitLong({ ...s, out: at }, run.slice(0, k + 1)), ...splitLong({ ...s, in: at }, run.slice(k + 1))];
}

export function planTalking(src: string, words: Word[], clipSecs: number): { segments: Segment[]; dropped: Dropped[] } {
  if (!words.length) throw new Error(`${src}: no speech found. For silent clips use --kind montage`);
  const dropped: Dropped[] = [];
  const spoken = words.filter((w) => {
    if (!FILLERS.has(key(w.word))) return true;
    dropped.push({ src, in: r3(w.startSeconds), out: r3(w.endSeconds), reason: 'filler', text: w.word.trim() });
    return false;
  });
  const lines = sentences(spoken);
  const keep: Word[] = [];
  // Words either side of something removed must not be joined into one run.
  const removed = dropped.map((d) => d.in);
  lines.forEach((line, i) => {
    if (i + 1 < lines.length && isRetake(line, lines[i + 1])) {
      dropped.push({ src, in: r3(line[0].startSeconds), out: r3(line[line.length - 1].endSeconds), reason: 'said again right after', text: say(line) });
      removed.push(line[0].startSeconds);
    } else keep.push(...line);
  });
  if (!keep.length) throw new Error(`${src}: nothing left after removing fillers`);

  const runs: Word[][] = [[keep[0]]];
  for (let i = 1; i < keep.length; i++) {
    const a = keep[i - 1], b = keep[i];
    const gone = removed.some((t) => t >= a.endSeconds - 0.01 && t < b.startSeconds);
    if (gone || b.startSeconds - a.endSeconds > MAX_SPEECH_GAP_SECS) runs.push([b]);
    else runs[runs.length - 1].push(b);
  }
  // Padding never reaches into a removed filler or take, or past the neighbouring word.
  const edges = [...words].sort((p, q) => p.startSeconds - q.startSeconds);
  const pieces = runs.flatMap((run): Segment[] => {
    const first = run[0], last = run[run.length - 1];
    const before = Math.max(0, ...edges.filter((w) => w.endSeconds <= first.startSeconds + 0.001).map((w) => w.endSeconds));
    const after = Math.min(clipSecs, ...edges.filter((w) => w.startSeconds >= last.endSeconds - 0.001).map((w) => w.startSeconds));
    const start = Math.max(before, first.startSeconds - PAD_BEFORE_SECS), end = Math.min(after, last.endSeconds + PAD_AFTER_SECS);
    return splitLong({ src, in: r3(snap(start)), out: r3(Math.max(snap(end), snap(start) + 1 / FPS)) }, run);
  });
  const segments = pieces.map((s, i): Segment => ({ ...s, zoom: i % 2 ? TALKING_PUNCH : 1, push: TALKING_PUSH }));
  dropped.sort((p, q) => p.in - q.in);
  return { segments, dropped };
}

/** Moves clip word timings onto the finished timeline. */
export function retimeWords(segments: Segment[], wordsBySrc: Record<string, Word[]>): Word[] {
  const out: Word[] = [];
  let t = 0;
  for (const s of segments) {
    for (const w of wordsBySrc[s.src] ?? []) {
      const mid = (w.startSeconds + w.endSeconds) / 2;
      if (mid < s.in || mid >= s.out || FILLERS.has(key(w.word))) continue;
      out.push({ word: w.word.trim(), startSeconds: r3(t + Math.max(0, w.startSeconds - s.in)), endSeconds: r3(t + Math.min(s.out, w.endSeconds) - s.in) });
    }
    t += s.out - s.in;
  }
  return out;
}

// ---- montage ----

/** Where cuts may land: just before a new line or clause starts, or on a beat. */
export function lineStarts(words: Word[]): number[] {
  const out: number[] = [];
  for (let i = 1; i < words.length; i++) {
    const gap = words[i].startSeconds - words[i - 1].endSeconds;
    if (endsClause(words[i - 1].word) || gap >= 0.25) out.push(r3(words[i].startSeconds - Math.min(0.06, Math.max(0, gap / 2))));
  }
  return out;
}

/** Shot lengths that fill `total`, close to `target`, landing on `anchors` where one is near enough. */
export function shotLengths(total: number, target: number, anchors: number[], maxShot = HOLD_MAX_SECS, beat = 0): number[] {
  if (total < MIN_SHOT_SECS) throw new Error('the piece is shorter than one shot');
  const out: number[] = [];
  let t = 0;
  for (let i = 0; ; i++) {
    const left = total - t;
    if (left <= maxShot && (left < target * 1.5 || left < 2 * MIN_SHOT_SECS)) { out.push(left); break; }
    const want = Math.min(maxShot, Math.max(MIN_SHOT_SECS, target * PACE[(i + beat) % PACE.length]));
    const near = anchors.filter((a) => a - t >= MIN_SHOT_SECS && a - t <= maxShot && total - a >= MIN_SHOT_SECS);
    const best = near.sort((a, b) => Math.abs(a - t - want) - Math.abs(b - t - want))[0];
    const len = best !== undefined && Math.abs(best - t - want) <= target * 0.6 ? best - t : Math.min(want, left - MIN_SHOT_SECS);
    out.push(len); t += len;
  }
  // Snap the running edges, not the lengths, so rounding never adds up.
  let edge = 0, last = 0;
  return out.map((l) => { edge += l; const e = snap(edge); const d = r3(e - last); last = e; return d; });
}

/** Aim under the hold limit, or every longer shot in the rhythm would be cut off at the same 4 s. */
export const TARGET_CEILING_SECS = HOLD_MAX_SECS * 0.8;

export interface RawClip { src: string; secs: number; motion: number[] }

/**
 * Where the cut moves from each clip to the next: in proportion to clip length, landing on a line start when one
 * is near and the clips on both sides still have the footage. Never loops or freezes a clip.
 */
export function clipEdges(total: number, clips: RawClip[], anchors: number[]): number[] {
  const have = clips.reduce((a, c) => a + c.secs, 0);
  if (have < total) throw new Error(`the clips hold ${have.toFixed(1)} s and the cut needs ${total.toFixed(1)} s: add ${(total - have).toFixed(1)} s of footage (free-gen video-wan makes 5 s shots)`);
  if (total < clips.length * MIN_SHOT_SECS) throw new Error(`${clips.length} clips won't fit in ${total.toFixed(1)} s: use fewer clips`);
  const edges = [0];
  for (let i = 0; i < clips.length - 1; i++) {
    const from = edges[i], rest = clips.slice(i + 1), restHave = rest.reduce((a, c) => a + c.secs, 0);
    const lo = Math.max(from + MIN_SHOT_SECS, total - restHave), hi = Math.min(from + clips[i].secs, total - rest.length * MIN_SHOT_SECS);
    if (lo > hi + 1e-6) throw new Error(`${clips[i].src} is too short to use`);
    const want = Math.min(hi, Math.max(lo, from + (total - from) * (clips[i].secs / (clips[i].secs + restHave))));
    const near = anchors.filter((a) => a >= lo && a <= hi).sort((x, y) => Math.abs(x - want) - Math.abs(y - want))[0];
    const at = near ?? want;
    // Snap inward, so rounding to a frame never asks for footage that isn't there.
    edges.push(r3(Math.min(Math.floor(hi * FPS + 1e-6) / FPS, Math.max(Math.ceil(lo * FPS - 1e-6) / FPS, snap(at)))));
  }
  return [...edges, total];
}

/** In-points for consecutive shots from one clip: in order, no overlap, on its liveliest stretches. */
export function placeInClip(lengths: number[], clip: RawClip, step = 0.25): number[] {
  const slots = Math.floor(clip.secs / step);
  const lens = lengths.map((l) => Math.ceil(l / step - 1e-6));
  if (lens.reduce((a, b) => a + b, 0) > slots) { // too tight for the grid: lay them end to end
    let t = 0; return lengths.map((l) => { const at = t; t += l; return r3(at); });
  }
  const at = (i: number) => clip.motion[Math.min(clip.motion.length - 1, Math.floor(i * step))] ?? 0;
  const sum = [0]; for (let i = 0; i < slots; i++) sum.push(sum[i] + at(i));
  const n = lens.length;
  const best = Array.from({ length: n + 1 }, () => new Array<number>(slots + 1).fill(-Infinity));
  const took = Array.from({ length: n + 1 }, () => new Array<boolean>(slots + 1).fill(false));
  best[0].fill(0);
  for (let k = 1; k <= n; k++) for (let e = 1; e <= slots; e++) {
    best[k][e] = best[k][e - 1];
    const s = e - lens[k - 1];
    if (s >= 0 && best[k - 1][s] + sum[e] - sum[s] > best[k][e] + 1e-9) { best[k][e] = best[k - 1][s] + sum[e] - sum[s]; took[k][e] = true; }
  }
  const out = new Array<number>(n);
  for (let k = n, e = slots; k > 0; e--) if (took[k][e]) { e -= lens[k - 1]; out[k - 1] = r3(e * step); e++; k--; }
  return out;
}

/** True when any second of the stretch is quiet. */
const quiet = (clip: RawClip, from: number, to: number) => clip.motion.slice(Math.floor(from), Math.ceil(to)).some((m) => m < QUIET_MOTION);

export function planMontage(total: number, target: number, anchors: number[], clips: RawClip[]): Segment[] {
  const edges = clipEdges(total, clips, anchors), pace = Math.min(target, TARGET_CEILING_SECS);
  return clips.flatMap((clip, c) => {
    const from = edges[c], secs = r3(edges[c + 1] - from);
    const lengths = shotLengths(secs, pace, anchors.map((a) => a - from).filter((a) => a > 0 && a < secs), HOLD_MAX_SECS, c * 2);
    return placeInClip(lengths, clip).map((at, k): Segment => ({ src: clip.src, in: at, out: r3(at + lengths[k]), zoom: k % 2 ? MONTAGE_PUNCH : 1, ...(quiet(clip, at, at + lengths[k]) ? { push: QUIET_PUSH } : {}) }));
  });
}

// ---- captions ----

/** Cues of at most 5 words; never across a sentence end or a held pause; no lone last word where avoidable. */
export function cuesFromWords(words: Word[], endSecs: number): SubtitleCue[] {
  const groups: Word[][] = [];
  let line: Word[] = [];
  const flush = () => {
    const n = Math.ceil(line.length / READABLE_MAX_WORDS_PER_CUE);
    for (let i = 0, at = 0; i < n; i++) { const take = Math.floor((line.length - at) / (n - i)); groups.push(line.slice(at, at + take)); at += take; }
    line = [];
  };
  words.forEach((w, i) => {
    line.push(w);
    const next = words[i + 1];
    if (!next || endsClause(w.word) && (endsSentence(w.word) || line.length >= 3) || next.startSeconds - w.endSeconds >= Math.min(PAUSE_BREAK_SECS, 0.5)) flush();
  });
  return groups.filter((g) => g.length).map((g, i, all) => {
    const start = i === 0 && g[0].startSeconds < 1 ? 0 : g[0].startSeconds;
    const next = all[i + 1]?.[0].startSeconds ?? endSecs;
    const text = say(g);
    const mid = Math.ceil(g.length / 2);
    const broken = text.length > 18 && g.length > 1 ? `${say(g.slice(0, mid))}\n${say(g.slice(mid))}` : text;
    return { startSeconds: r3(start), endSeconds: r3(Math.min(next, Math.max(g[g.length - 1].endSeconds + 0.25, start + 0.5))), text: broken };
  });
}

const stamp = (s: number) => { const ms = Math.round(s * 1000); const p = (n: number, l = 2) => String(n).padStart(l, '0'); return `${p(Math.floor(ms / 3600000))}:${p(Math.floor(ms / 60000) % 60)}:${p(Math.floor(ms / 1000) % 60)},${p(ms % 1000, 3)}`; };
export const toSrt = (cues: SubtitleCue[]) => cues.map((c, i) => `${i + 1}\n${stamp(c.startSeconds)} --> ${stamp(c.endSeconds)}\n${c.text}\n`).join('\n');

// ---- validation and filters ----

export const editSecs = (e: Pick<EditList, 'segments'>) => r3(e.segments.reduce((t, s) => t + s.out - s.in, 0));

export function editProblems(e: EditList, clipSecs: Record<string, number>): string[] {
  const out: string[] = [];
  if (!e.segments?.length) out.push('no segments');
  if (!/^[A-Za-z0-9_-]+$/.test(e.id ?? '')) out.push('id may only use letters, digits, - and _');
  if (e.kind !== 'talking' && e.kind !== 'montage') out.push('kind must be talking or montage');
  (e.segments ?? []).forEach((s, i) => {
    const n = `segment ${i + 1}`;
    if (!(s.src in clipSecs)) { out.push(`${n}: ${s.src} not found`); return; }
    if (!(s.in >= 0 && s.out > s.in)) out.push(`${n}: needs 0 <= in < out`);
    else if (s.out > clipSecs[s.src] + 0.05) out.push(`${n}: ends at ${s.out} s but ${s.src} is ${clipSecs[s.src].toFixed(2)} s long`);
    if (s.zoom !== undefined && !(s.zoom >= 1 && s.zoom <= 2)) out.push(`${n}: zoom must be 1 to 2`);
    if (s.push !== undefined && !(s.push >= 1 && s.push <= 1.5)) out.push(`${n}: push must be 1 to 1.5`);
    if (s.focus && !(s.focus.length === 2 && s.focus.every((v) => v >= 0 && v <= 1))) out.push(`${n}: focus must be two numbers from 0 to 1`);
  });
  if (e.kind === 'talking' && e.clip_transitions?.some((t) => t.type !== 'cut')) out.push('talking edits use cuts only: a blend would overlap two sentences');
  if (e.kind === 'montage' && !e.voice && !e.music) out.push('a montage needs a voice or music');
  return out;
}

/** Fill the vertical frame from any source shape, punch in around the focus point, and push in slowly if asked. */
export function frameFilter(s: Segment, fps = FPS, frames = 0): string {
  const z = s.zoom ?? 1, [fx, fy] = s.focus ?? [0.5, 0.42];
  // A push is drawn at double size: moving the crop by whole pixels at 1080 shows as shimmer.
  const push = (s.push ?? 1) > 1 && frames > 1, k = push ? 2 : 1;
  const even = (n: number) => 2 * Math.round((n * z * k) / 2);
  const fill = `scale=${even(WIDTH)}:${even(HEIGHT)}:force_original_aspect_ratio=increase:flags=${push ? 'bicubic' : 'lanczos'},crop=${WIDTH * k}:${HEIGHT * k}:(iw-ow)*${fx}:(ih-oh)*${fy},setsar=1,fps=${fps}`;
  const move = push ? `,zoompan=z='1+${r3(s.push! - 1)}*on/${frames - 1}':x='(iw-iw/zoom)*${fx}':y='(ih-ih/zoom)*${fy}':d=1:s=${WIDTH}x${HEIGHT}:fps=${fps}` : '';
  return `${fill}${move},format=yuv420p`;
}

/** Speech from the kept segments, joined with short fades so no edge clicks. Inputs 0..n-1 are the sources. */
export function speechFilter(segments: Segment[], input: (src: string) => number): string {
  const f = 0.012;
  const parts = segments.map((s, i) => {
    const d = r3(s.out - s.in);
    return `[${input(s.src)}:a]atrim=start=${s.in}:end=${s.out},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,apad=whole_dur=${d},atrim=end=${d},afade=t=in:d=${f},afade=t=out:st=${r3(Math.max(0, d - f))}:d=${f}[s${i}]`;
  });
  return `${parts.join(';')};${segments.map((_, i) => `[s${i}]`).join('')}concat=n=${segments.length}:v=0:a=1,highpass=f=70[voice]`;
}
