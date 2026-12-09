import { test } from 'node:test';
import assert from 'node:assert/strict';
import {
  MAX_NEW_PITCHES_PER_WEEK,
  adLibraryUrl,
  followUpsDue,
  loadProspects,
  nextToPitch,
  score,
  validateAll,
  type Prospect,
} from './lib/ads-prospects.ts';

const sig = (active_ads: number, video_share: number, oldest = 0) => ({
  checked_on: '2026-12-08',
  active_ads,
  video_share,
  oldest_active_days: oldest,
});

test('ads/prospects.json is valid', () => {
  assert.deepEqual(validateAll(loadProspects()), []);
});

test('a pitch must carry a spec cut', () => {
  const p: Prospect = {
    brand: 'X',
    status: 'pitched',
    pitched_on: '2026-12-01',
  };
  assert.ok(validateAll([p]).some((e) => e.includes('spec cut')));
});

test('qualified needs Ad Library signals', () => {
  assert.ok(validateAll([{ brand: 'X', status: 'qualified' }]).length > 0);
});

test('duplicates are rejected', () => {
  assert.ok(
    validateAll([
      { brand: 'A', status: 'idea' },
      { brand: 'a ', status: 'idea' },
    ]).some((e) => e.startsWith('duplicate')),
  );
});

test('score favours active, video-heavy, long-running spend', () => {
  const strong: Prospect = {
    brand: 'S',
    status: 'qualified',
    signals: sig(40, 0.9, 60),
  };
  const weak: Prospect = {
    brand: 'W',
    status: 'qualified',
    signals: sig(2, 0.1),
  };
  assert.ok(score(strong) > score(weak));
});

test('weekly cap limits next pitches', () => {
  const today = '2026-12-08';
  const done: Prospect[] = Array.from({ length: 3 }, (_, i) => ({
    brand: `P${i}`,
    status: 'pitched',
    pitched_on: '2026-12-06',
    spec_cuts: ['a'],
  }));
  const queue: Prospect[] = Array.from({ length: 6 }, (_, i) => ({
    brand: `Q${i}`,
    status: 'qualified',
    signals: sig(i * 5, 0.5),
  }));
  const next = nextToPitch([...done, ...queue], today);
  assert.equal(next.length, MAX_NEW_PITCHES_PER_WEEK - 3);
  assert.equal(next[0].brand, 'Q5');
});

test('one follow-up after 6 days, none after it is logged', () => {
  const a: Prospect = {
    brand: 'A',
    status: 'pitched',
    pitched_on: '2026-12-01',
    spec_cuts: ['a'],
  };
  const b: Prospect = { ...a, brand: 'B', followed_up_on: '2026-12-07' };
  const c: Prospect = { ...a, brand: 'C', pitched_on: '2026-12-06' };
  assert.deepEqual(
    followUpsDue([a, b, c], '2026-12-08').map((p) => p.brand),
    ['A'],
  );
});

test('ad library link encodes the brand', () => {
  assert.ok(adLibraryUrl('Buck Mason').endsWith('q=Buck%20Mason'));
});
