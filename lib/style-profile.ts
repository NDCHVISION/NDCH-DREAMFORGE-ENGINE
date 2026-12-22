/**
 * Style profile (docs/FREE_EDIT.md): what our own best-performing pieces have in common, in numbers,
 * so a new cut can be compared with them. Learned only from NDCH renders, never from someone else's reel.
 *
 * It advises; it never blocks. The reels it learns from are few and their view counts are small, and two
 * of them break rules written since (AXIOM opens on a 10 s shot). So hub rules always win: any learned
 * number a rule already forbids is pulled back to the rule (`clamped`), and rule 37 stays the gate.
 */
import { spawnSync } from 'node:child_process';
import { HOLD_MAX_SECS, STALL_MOTION_MAX, measureCompositions, measureMotion } from './release-gate.ts';

export interface StyleMetrics {
  durationSecs: number;
  openingShotSecs: number;
  typicalShotSecs: number;
  longestShotSecs: number;
  shotsPerMinute: number;
  openingMotion: number;
  medianMotion: number;
  peakMotion: number;
  brightness: number;
  saturation: number;
  lufs: number;
  loudnessRange: number;
}
export type MetricName = keyof StyleMetrics;

export interface ReferenceRecord { name: string; file: string; why: string; metrics: StyleMetrics }
export interface Band { target: number; low: number; high: number; clamped?: string }
export interface StyleProfile { name: string; learnedAt: string; references: ReferenceRecord[]; bands: Record<MetricName, Band> }

/** Fewer than this and one odd reel sets the style. */
export const MIN_REFERENCES = 3;
/** Room added on each side of the references' own range. */
export const BAND_MARGIN = 0.2;

const LABEL: Record<MetricName, string> = {
  durationSecs: 'length (s)', openingShotSecs: 'opening shot (s)', typicalShotSecs: 'typical shot (s)', longestShotSecs: 'longest shot (s)',
  shotsPerMinute: 'shots a minute', openingMotion: 'movement, first second', medianMotion: 'movement, typical', peakMotion: 'movement, peak',
  brightness: 'brightness (0-255)', saturation: 'colour strength (0-181)', lufs: 'loudness (LUFS)', loudnessRange: 'loudness range (LU)',
};
export const METRICS = Object.keys(LABEL) as MetricName[];

const r2 = (n: number) => Math.round(n * 100) / 100;
export function median(xs: number[]): number {
  if (!xs.length) return 0;
  const s = [...xs].sort((a, b) => a - b), m = s.length >> 1;
  return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2;
}

/** Limits that already exist as rules. `max` / `min` / `fixed` are never loosened by what a reference did. */
const RULES: Partial<Record<MetricName, { min?: number; max?: number; fixed?: [number, number, number]; rule: string }>> = {
  openingShotSecs: { max: HOLD_MAX_SECS, rule: 'rule 37: no composition held over 4 s' },
  typicalShotSecs: { max: HOLD_MAX_SECS, rule: 'rule 37: no composition held over 4 s' },
  longestShotSecs: { max: HOLD_MAX_SECS, rule: 'rule 37: no composition held over 4 s' },
  shotsPerMinute: { min: 60 / HOLD_MAX_SECS, rule: 'rule 37: no composition held over 4 s' },
  openingMotion: { min: STALL_MOTION_MAX, rule: 'rule 37: no stalled picture' },
  medianMotion: { min: STALL_MOTION_MAX, rule: 'rule 37: no stalled picture' },
  lufs: { fixed: [-14, -15, -13], rule: 'render spec: -14 LUFS, plus or minus 1' },
};

export function buildProfile(name: string, references: ReferenceRecord[], learnedAt: string): StyleProfile {
  if (references.length < MIN_REFERENCES) throw new Error(`a style profile needs at least ${MIN_REFERENCES} references, got ${references.length}`);
  const bands = {} as Record<MetricName, Band>;
  for (const m of METRICS) {
    const xs = references.map((r) => r.metrics[m]);
    if (xs.some((x) => !Number.isFinite(x))) throw new Error(`${m} is missing from a reference`);
    const lo = Math.min(...xs), hi = Math.max(...xs);
    const learned: Band = { target: median(xs), low: lo - Math.abs(lo) * BAND_MARGIN, high: hi + Math.abs(hi) * BAND_MARGIN };
    const rule = RULES[m];
    let band = learned;
    if (rule?.fixed) band = { target: rule.fixed[0], low: rule.fixed[1], high: rule.fixed[2] };
    else if (rule) {
      const fit = (x: number) => Math.min(rule.max ?? Infinity, Math.max(rule.min ?? -Infinity, x));
      band = { target: fit(learned.target), low: fit(learned.low), high: fit(learned.high) };
    }
    const moved = band.target !== learned.target || band.low !== learned.low || band.high !== learned.high;
    bands[m] = { target: r2(band.target), low: r2(band.low), high: r2(band.high), ...(rule && moved ? { clamped: rule.rule } : {}) };
  }
  return { name, learnedAt, references, bands };
}

export interface StyleNote { metric: MetricName; value: number; band: Band; inBand: boolean; text: string }
export function compareToProfile(metrics: StyleMetrics, profile: StyleProfile): StyleNote[] {
  return METRICS.map((metric) => {
    const value = metrics[metric], band = profile.bands[metric];
    const inBand = value >= band.low - 1e-9 && value <= band.high + 1e-9;
    const side = inBand ? 'in range' : value < band.low ? 'below' : 'above';
    return { metric, value, band, inBand, text: `${LABEL[metric]}: ${value} (${side}; ${band.low} to ${band.high}, target ${band.target})` };
  });
}

/** Shorter than this is a blend or a fast move passing through, not a shot a viewer registers. */
export const MIN_READ_SECS = 0.5;

/** Folds flickers into the shot before them (a flicker that opens the piece joins the next). */
export function mergeFlickers(spans: [number, number][]): [number, number][] {
  const out: [number, number][] = [];
  for (const [a, b] of spans) {
    const prev = out[out.length - 1];
    if (prev && (b - a < MIN_READ_SECS || prev[1] - prev[0] < MIN_READ_SECS)) prev[1] = b;
    else out.push([a, b]);
  }
  return out;
}

/**
 * Shot numbers from composition spans (blended joins count, which a cut detector misses). The typical shot is
 * weighted by time: the length of shot that the middle second of screen time belongs to. A plain median is
 * dragged to nothing by the flickers a fast move leaves (THE ASCENT read 0.13 s).
 */
export function shotStats(raw: [number, number][]): Pick<StyleMetrics, 'openingShotSecs' | 'typicalShotSecs' | 'longestShotSecs' | 'shotsPerMinute'> {
  if (!raw.length) throw new Error('no frames to measure');
  const spans = mergeFlickers(raw), lens = spans.map(([a, b]) => b - a);
  const total = lens.reduce((x, y) => x + y, 0);
  let seen = 0;
  const typical = [...lens].sort((x, y) => x - y).find((l) => (seen += l) >= total / 2)!;
  return { openingShotSecs: r2(lens[0]), typicalShotSecs: r2(typical), longestShotSecs: r2(Math.max(...lens)), shotsPerMinute: r2((lens.length / total) * 60) };
}

function signalStats(path: string): { brightness: number; saturation: number } {
  const r = spawnSync('ffmpeg', ['-v', 'error', '-i', path, '-an', '-vf', 'fps=2,scale=270:-2,signalstats,metadata=print:file=-', '-f', 'null', '-'], { encoding: 'utf8', maxBuffer: 1 << 28 });
  const all = (k: string) => [...(r.stdout ?? '').matchAll(new RegExp(`signalstats\\.${k}=([\\d.]+)`, 'g'))].map((m) => Number(m[1]));
  const y = all('YAVG'), s = all('SATAVG');
  if (r.status !== 0 || !y.length) throw new Error(`could not measure colour in ${path}: ${String(r.stderr).slice(0, 200)}`);
  return { brightness: r2(median(y)), saturation: r2(median(s)) };
}

export function measureLoudness(path: string): { lufs: number; loudnessRange: number } {
  const r = spawnSync('ffmpeg', ['-hide_banner', '-nostats', '-i', path, '-vn', '-af', 'ebur128', '-f', 'null', '-'], { encoding: 'utf8', maxBuffer: 1 << 28 });
  const tail = (r.stderr ?? '').split('Summary:').pop() ?? '';
  const i = /I:\s+(-?[\d.]+) LUFS/.exec(tail), l = /LRA:\s+(-?[\d.]+) LU/.exec(tail);
  if (r.status !== 0 || !i || !l) throw new Error(`could not measure loudness in ${path} (does it have sound?)`);
  return { lufs: Number(i[1]), loudnessRange: Number(l[1]) };
}

export function measureStyle(path: string): StyleMetrics {
  const spans = measureCompositions(path);
  const motion = measureMotion(path);
  if (!motion.length) throw new Error(`${path} is under a second long`);
  return {
    durationSecs: r2(spans[spans.length - 1][1]), ...shotStats(spans),
    openingMotion: r2(motion[0]), medianMotion: r2(median(motion)), peakMotion: r2(Math.max(...motion)),
    ...signalStats(path), ...measureLoudness(path),
  };
}
