import test from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
import { METRICS, MIN_REFERENCES, buildProfile, compareToProfile, mergeFlickers, shotStats, type ReferenceRecord, type StyleMetrics, type StyleProfile } from './lib/style-profile.ts';
import { HOLD_MAX_SECS } from './lib/release-gate.ts';

const m = (o: Partial<StyleMetrics> = {}): StyleMetrics => ({
  durationSecs: 30, openingShotSecs: 2, typicalShotSecs: 2.5, longestShotSecs: 3.5, shotsPerMinute: 24, openingMotion: 5, medianMotion: 3,
  peakMotion: 12, brightness: 50, saturation: 10, lufs: -14, loudnessRange: 3, ...o,
});
const ref = (name: string, o: Partial<StyleMetrics> = {}): ReferenceRecord => ({ name, file: name, why: 'test', metrics: m(o) });

test('style: too few references are refused', () => {
  assert.throws(() => buildProfile('x', [ref('a'), ref('b')], '2026-12-21'), new RegExp(`at least ${MIN_REFERENCES}`));
});

test('style: hub rules beat what a popular reel did', () => {
  const p = buildProfile('x', [ref('a', { openingShotSecs: 10, lufs: -17, openingMotion: 0.1 }), ref('b', { openingShotSecs: 9 }), ref('c', { openingShotSecs: 8 })], '2026-12-21');
  assert.equal(p.bands.openingShotSecs.target, HOLD_MAX_SECS);
  assert.equal(p.bands.openingShotSecs.high, HOLD_MAX_SECS);
  assert.match(p.bands.openingShotSecs.clamped!, /rule 37/);
  assert.ok(p.bands.openingMotion.low >= 1);
  assert.deepEqual([p.bands.lufs.low, p.bands.lufs.high], [-15, -13]);
});

test('style: bands widen the references range and comparison names the side', () => {
  const p = buildProfile('x', [ref('a', { brightness: 40 }), ref('b', { brightness: 50 }), ref('c', { brightness: 80 })], '2026-12-21');
  assert.deepEqual([p.bands.brightness.low, p.bands.brightness.target, p.bands.brightness.high], [32, 50, 96]);
  const n = compareToProfile(m({ brightness: 120 }), p).find((x) => x.metric === 'brightness')!;
  assert.equal(n.inBand, false);
  assert.match(n.text, /above/);
  assert.equal(compareToProfile(m(), p).length, METRICS.length);
});

test('style: flickers from a fast move are not counted as shots', () => {
  const spans: [number, number][] = [[0, 0.1], [0.1, 3], [3, 3.1], [3.1, 3.2], [3.2, 6], [6, 10]];
  assert.deepEqual(mergeFlickers(spans), [[0, 3.2], [3.2, 6], [6, 10]]);
  const s = shotStats(spans);
  assert.equal(s.typicalShotSecs, 3.2);
  assert.equal(s.longestShotSecs, 4);
  assert.equal(s.shotsPerMinute, 18);
});

test('style: the committed profile matches its sources and obeys the rules', () => {
  const p = JSON.parse(readFileSync('style/ndch-winners.json', 'utf8')) as StyleProfile;
  const src = JSON.parse(readFileSync('style/ndch-winners.sources.json', 'utf8')) as { name: string; references: { name: string; file?: string }[] };
  assert.deepEqual(p.references.map((r) => r.name), src.references.map((r) => r.name));
  for (const r of src.references) if (r.file) assert.ok(existsSync(r.file), r.file);
  assert.deepEqual(p.bands, buildProfile(p.name, p.references, p.learnedAt).bands);
  assert.ok(p.bands.longestShotSecs.high <= HOLD_MAX_SECS);
});
