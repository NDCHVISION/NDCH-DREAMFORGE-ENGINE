/**
 * Release gate (DIRECTION.md rule 37): checks on the exact file that will be posted. The first four are
 * findings that Gemini 4 Neon made on every reel in the 2026-12-13 trial (docs/GEMINI_REVIEW_TRIAL_2026-12-13.md)
 * and that no machine check covered; the fifth is the owner's copy rules applied to the burned-in captions:
 *
 *   hook-text     the first caption is on screen from frame one        (first cue starts by 0.10 s)
 *   voice-gap     no dead air between spoken lines                    (gap between cues at most 1.5 s)
 *   hold          no single composition held too long                  (at most 4.0 s, up to the last line)
 *   stall         no stretch where the picture all but stops moving    (under 1.0 motion for 2 s or more)
 *   caption-copy  captions follow lib/copy-lint.ts                     (no em dashes, invisibles, banned phrases)
 *   caption-sync  no caption shows a word before a held pause ends      (no pause of 0.6 s or more inside one cue;
 *                 needs the spoken word timings, --words; Gemini review of 037 MAYBE render 10: 'maybe' 1.8 s early)
 *                 and every cue starts within 0.3 s of its first spoken word, late or early
 *                 (Astra trial, 2026-12-19: 031 SAME IRON captions trailed the voice by up to 2 s; an audit of
 *                 engine 037 to 043 found the same drift in every reel, docs/CAPTION_SYNC_AUDIT_2026-12-22.md)
 *
 * The Express workflow runs it before the upload, like the loop seam check, so a reel that fails is
 * never released. From reel RELEASE_GATE_FROM (engine number) it blocks; earlier reels are reported only.
 * A failed check ships only with a reason in the seed's `release_gate_waiver` ({ "<check>": "<why>" }).
 * Limits start loose on purpose; tighten them once reels pass cleanly.
 */
import { spawnSync } from 'node:child_process';
import { lintCopy } from './copy-lint.ts';
import { HOLD_MAX_PAUSE } from './voice-holds.ts';
import { PAUSE_BREAK_SECS } from './elevenlabs-alignment.ts';

export const RELEASE_GATE_FROM = 42;
export const HOOK_TEXT_MAX_START_SECS = 0.1;
export const VOICE_GAP_MAX_SECS = HOLD_MAX_PAUSE;
export const HOLD_MAX_SECS = 4.0;
/** Frames whose 18×32 grey layout correlates below this with the shot's first frame start a new composition. */
export const HOLD_CORR_BREAK = 0.5;
export const STALL_MOTION_MAX = 1.0;
export const STALL_MIN_SECS = 2;
export const WAIVER_MIN_CHARS = 20;
export const CAPTION_START_MAX_OFF_SECS = 0.3;

export const CHECKS = ['hook-text', 'voice-gap', 'hold', 'stall', 'caption-copy', 'caption-sync'] as const;
export type Check = (typeof CHECKS)[number];
export interface Cue { start: number; end: number; text: string }
export interface CheckResult { check: Check; ok: boolean; detail: string; problems: string[]; waived?: string }

// ---- pure ----

const ts = (s: string) => { const m = /(\d+):(\d+):(\d+)[,.](\d+)/.exec(s); return m ? +m[1] * 3600 + +m[2] * 60 + +m[3] + +m[4] / 10 ** m[4].length : NaN; };

export function parseSrt(srt: string): Cue[] {
  return srt.replace(/\r/g, '').split(/\n\s*\n/).map((block) => {
    const lines = block.trim().split('\n');
    const i = lines.findIndex((l) => l.includes('-->'));
    if (i < 0) return null;
    const [a, b] = lines[i].split('-->');
    return { start: ts(a), end: ts(b), text: lines.slice(i + 1).join(' ').trim() };
  }).filter((c): c is Cue => !!c && Number.isFinite(c.start) && Number.isFinite(c.end)).sort((x, y) => x.start - y.start);
}

const f = (n: number) => `${n.toFixed(2)} s`;

export function hookTextCheck(cues: Cue[]): CheckResult {
  if (!cues.length) return { check: 'hook-text', ok: false, detail: 'no captions found', problems: ['the reel has no captions, so no hook line on frame one'] };
  const s = cues[0].start;
  const ok = s <= HOOK_TEXT_MAX_START_SECS;
  return { check: 'hook-text', ok, detail: `first caption at ${f(s)} (max ${f(HOOK_TEXT_MAX_START_SECS)})`, problems: ok ? [] : [`first caption "${cues[0].text}" starts at ${f(s)}; the hook line must be on screen from frame one`] };
}

export function voiceGapCheck(cues: Cue[]): CheckResult {
  const problems: string[] = [];
  let worst = 0;
  for (let i = 1; i < cues.length; i++) {
    const gap = cues[i].start - cues[i - 1].end;
    worst = Math.max(worst, gap);
    if (gap > VOICE_GAP_MAX_SECS + 1e-6) problems.push(`${f(gap)} of dead air from ${f(cues[i - 1].end)} to ${f(cues[i].start)} (before "${cues[i].text}")`);
  }
  return { check: 'voice-gap', ok: !problems.length, detail: `longest gap ${f(worst)} (max ${f(VOICE_GAP_MAX_SECS)})`, problems };
}

/** The burned-in captions follow the copy rules too: no em dashes, no invisible characters, no banned phrases. */
export function captionCopyCheck(cues: Cue[]): CheckResult {
  const problems: string[] = [];
  for (const c of cues) for (const e of lintCopy(c.text).errors) problems.push(`${f(c.start)} "${c.text}": ${e.message}`);
  return { check: 'caption-copy', ok: !problems.length, detail: problems.length ? `${problems.length} caption copy problem(s)` : 'captions follow the copy rules', problems };
}

/** Pearson correlation of two equal-length vectors. */
export interface SpokenWord { word: string; startSeconds: number; endSeconds: number }

/** Each caption cue may only hold words spoken without a held pause between them. */
export function captionSyncCheck(cues: Cue[], words: SpokenWord[] | undefined): CheckResult {
  if (!words) return { check: 'caption-sync', ok: true, detail: 'skipped (no word timings given)', problems: [] };
  const problems: string[] = [];
  for (const c of cues) {
    const inCue = words.filter(w => w.startSeconds >= c.start - 0.05 && w.startSeconds < c.end - 0.01);
    for (let i = 1; i < inCue.length; i++) {
      const gap = inCue[i].startSeconds - inCue[i - 1].endSeconds;
      if (gap >= PAUSE_BREAK_SECS) {
        problems.push(`"${inCue[i].word}" is on screen from ${f(c.start)} but spoken at ${f(inCue[i].startSeconds)} (a ${f(gap)} pause inside "${c.text.replace(/\n/g, ' ')}")`);
      }
    }
  }
  problems.push(...cueStartProblems(cues, words));
  return { check: 'caption-sync', ok: problems.length === 0, detail: problems.length ? `${problems.length} caption timing problem(s)` : 'every cue starts with its first spoken word and no word shows before a pause ends', problems };
}

const tok = (w: string) => w.toLowerCase().replace(/[\u2019]/g, "'").replace(/[^a-z0-9']/g, '');

/** Aligns caption words to spoken words (longest common subsequence) and checks each cue's start
 *  against the moment its first word is spoken. A cue whose first word isn't matched is skipped. */
export function cueStartProblems(cues: Cue[], words: SpokenWord[]): string[] {
  const cap: { t: string; cue: number; pos: number }[] = [];
  cues.forEach((c, ci) => c.text.split(/\s+/).map(tok).filter(Boolean).forEach((t, pos) => cap.push({ t, cue: ci, pos })));
  const sp = words.map(w => ({ t: tok(w.word), start: w.startSeconds })).filter(w => w.t);
  const n = cap.length, m = sp.length;
  const L: number[][] = Array.from({ length: n + 1 }, () => new Array(m + 1).fill(0));
  for (let i = n - 1; i >= 0; i--) for (let j = m - 1; j >= 0; j--) {
    L[i][j] = cap[i].t === sp[j].t ? L[i + 1][j + 1] + 1 : Math.max(L[i + 1][j], L[i][j + 1]);
  }
  const match = new Map<number, number>();
  for (let i = 0, j = 0; i < n && j < m;) {
    if (cap[i].t === sp[j].t) { match.set(i, j); i++; j++; }
    else if (L[i + 1][j] >= L[i][j + 1]) i++;
    else j++;
  }
  const problems: string[] = [];
  cap.forEach((c, i) => {
    if (c.pos !== 0 || !match.has(i)) return;
    const cue = cues[c.cue];
    const spoken = sp[match.get(i)!].start;
    const off = cue.start - spoken;
    if (Math.abs(off) > CAPTION_START_MAX_OFF_SECS) {
      problems.push(`"${cue.text.replace(/\n/g, ' ')}" is on screen from ${f(cue.start)} but spoken from ${f(spoken)} (${f(Math.abs(off))} ${off > 0 ? 'late' : 'early'})`);
    }
  });
  return problems;
}

export function corr(a: ArrayLike<number>, b: ArrayLike<number>): number {
  let ma = 0, mb = 0; const n = a.length;
  for (let i = 0; i < n; i++) { ma += a[i]; mb += b[i]; }
  ma /= n; mb /= n;
  let ab = 0, aa = 0, bb = 0;
  for (let i = 0; i < n; i++) { const x = a[i] - ma, y = b[i] - mb; ab += x * y; aa += x * x; bb += y * y; }
  return aa && bb ? ab / Math.sqrt(aa * bb) : (aa === bb ? 1 : 0);
}

/** Split thumbnails into compositions: a new one starts when a frame stops resembling the current one's first frame. */
export function compositions(thumbs: ArrayLike<number>[], fps: number): [number, number][] {
  if (!thumbs.length) return [];
  const out: [number, number][] = [];
  let start = 0;
  for (let i = 1; i < thumbs.length; i++) {
    if (corr(thumbs[start], thumbs[i]) < HOLD_CORR_BREAK) { out.push([start / fps, i / fps]); start = i; }
  }
  out.push([start / fps, thumbs.length / fps]);
  return out;
}

/** Holds are judged up to `untilSecs` (the last spoken line); the end title after it may hold. */
export function holdCheck(segs: [number, number][], untilSecs: number): CheckResult {
  const problems: string[] = [];
  let worst = 0;
  for (const [a, b0] of segs) {
    if (a >= untilSecs) break;
    const b = Math.min(b0, untilSecs);
    worst = Math.max(worst, b - a);
    if (b - a > HOLD_MAX_SECS + 1e-6) problems.push(`one composition held ${f(b - a)} from ${f(a)} to ${f(b)}: add a cut, punch-in or a new angle`);
  }
  return { check: 'hold', ok: !problems.length, detail: `${segs.length} compositions, longest ${f(worst)} before the last line (max ${f(HOLD_MAX_SECS)})`, problems };
}

export function stallCheck(perSecond: number[], untilSecs: number): CheckResult {
  const problems: string[] = [];
  let runStart = -1;
  const end = Math.min(perSecond.length, Math.ceil(untilSecs));
  for (let i = 0; i <= end; i++) {
    const low = i < end && perSecond[i] < STALL_MOTION_MAX;
    if (low && runStart < 0) runStart = i;
    if (!low && runStart >= 0) {
      if (i - runStart >= STALL_MIN_SECS) problems.push(`picture nearly still from ${runStart} s to ${i} s (motion under ${STALL_MOTION_MAX})`);
      runStart = -1;
    }
  }
  const min = perSecond.length ? Math.min(...perSecond.slice(0, end || undefined)) : 0;
  return { check: 'stall', ok: !problems.length, detail: `quietest second ${min.toFixed(1)} (stall = under ${STALL_MOTION_MAX} for ${STALL_MIN_SECS}+ s)`, problems };
}

/** Seed's release_gate_waiver: { check: reason }. Unknown checks or short reasons throw. */
export function resolveWaivers(raw: unknown, where = 'release_gate_waiver'): Partial<Record<Check, string>> {
  if (raw === undefined || raw === null) return {};
  if (typeof raw !== 'object' || Array.isArray(raw)) throw new Error(`${where} must be an object of { "<check>": "<reason>" }`);
  const out: Partial<Record<Check, string>> = {};
  for (const [k, v] of Object.entries(raw)) {
    if (!(CHECKS as readonly string[]).includes(k)) throw new Error(`${where}: unknown check "${k}" (one of ${CHECKS.join(', ')})`);
    if (typeof v !== 'string' || v.trim().length < WAIVER_MIN_CHARS) throw new Error(`${where}.${k} must say why this reel may ship anyway (a sentence, at least ${WAIVER_MIN_CHARS} characters)`);
    out[k as Check] = v.trim();
  }
  return out;
}

export function gateApplies(reelId: string): boolean {
  const n = Number(/NDCH_(\d+)/.exec(reelId)?.[1]);
  return Number.isFinite(n) && n >= RELEASE_GATE_FROM;
}

/** A pass belongs to one file: any re-encode, trim or re-cut after the gate needs the gate again. */
export function verifyReport(report: { status?: unknown; sha256?: unknown; results?: { ok?: unknown }[] }, sha256: string): string[] {
  const out: string[] = [];
  if (typeof report.sha256 !== 'string') out.push('the report has no sha256 (made before fingerprints); run the gate again');
  else if (report.sha256 !== sha256) out.push('this file is not the one the gate checked; run the gate on it');
  const cleanReport = report.status === 'report-only' && !!report.results?.length && report.results.every((r) => r.ok === true);
  if (report.status !== 'pass' && !cleanReport) out.push(`the gate's status is ${String(report.status)}, not pass`);
  return out;
}

export type GateStatus = 'pass' | 'fail' | 'report-only';
export function verdict(results: CheckResult[], waivers: Partial<Record<Check, string>>, applies: boolean): { status: GateStatus; results: CheckResult[] } {
  const rs = results.map((r) => (!r.ok && waivers[r.check] ? { ...r, waived: waivers[r.check] } : r));
  const failed = rs.some((r) => !r.ok && !r.waived);
  return { status: !failed ? 'pass' : applies ? 'fail' : 'report-only', results: rs };
}

// ---- measuring (ffmpeg) ----

function grayFrames(path: string, w: number, h: number): { frames: Uint8Array[]; fps: number } {
  const probe = spawnSync('ffprobe', ['-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=avg_frame_rate', '-of', 'csv=p=0', path], { encoding: 'utf8' });
  const [num, den] = (probe.stdout.trim() || '30/1').split('/').map(Number);
  const fps = den ? num / den : num || 30;
  const r = spawnSync('ffmpeg', ['-v', 'error', '-i', path, '-an', '-vf', `scale=${w}:${h}:flags=area,format=gray`, '-f', 'rawvideo', '-'], { maxBuffer: 1024 * 1024 * 1024 });
  if (r.status !== 0) throw new Error(`ffmpeg could not read ${path}: ${String(r.stderr).slice(0, 300)}`);
  const buf = r.stdout as Buffer, size = w * h, frames: Uint8Array[] = [];
  for (let o = 0; o + size <= buf.length; o += size) frames.push(buf.subarray(o, o + size));
  return { frames, fps };
}

export function measureCompositions(path: string): [number, number][] {
  const { frames, fps } = grayFrames(path, 18, 32);
  return compositions(frames, fps);
}

/** Mean absolute frame-to-frame change per second on a 270×480 grey picture (same scale as scripts/motion_profile.py). */
export function measureMotion(path: string): number[] {
  const { frames, fps } = grayFrames(path, 270, 480);
  const d: number[] = [];
  for (let i = 1; i < frames.length; i++) {
    const a = frames[i - 1], b = frames[i];
    let s = 0; for (let j = 0; j < a.length; j++) s += Math.abs(a[j] - b[j]);
    d.push(s / a.length);
  }
  const n = Math.round(fps), out: number[] = [];
  for (let i = 0; (i + 1) * n <= d.length; i++) out.push(d.slice(i * n, (i + 1) * n).reduce((x, y) => x + y, 0) / n);
  return out;
}
