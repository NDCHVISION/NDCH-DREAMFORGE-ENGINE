import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { COMPARE_PROMPT, compareCuts, type Run } from './lib/review-compare.js';

const run = (first: string, second: string, firstScore: number, secondScore: number, reviewer = 'x'): Run => ({ reviewer, date: '2026-12-30', first, second, firstScore, secondScore });

test('one order is never proof, however many times it is run', () => {
  assert.equal(compareCuts([run('old', 'new', 6, 9)]).winner, 'not proven');
  const v = compareCuts([run('old', 'new', 6, 9), run('old', 'new', 6, 9)]);
  assert.equal(v.winner, 'not proven');
  assert.equal(v.stable, false);
});

test('a winner that changes with the order is a tie', () => {
  const v = compareCuts([run('new', 'old', 7.9, 8.3), run('old', 'new', 7.2, 7.5)]);
  assert.equal(v.winner, 'tie');
  assert.equal(v.stable, false);
  assert.equal(v.secondSlotBonus, 0.35);
  assert.equal(v.swing, 1.1);
});

test('a real lead survives the swap', () => {
  const v = compareCuts([run('new', 'old', 7.5, 6.5), run('old', 'new', 6.5, 7.5)]);
  assert.equal(v.winner, 'new');
  assert.equal(v.stable, true);
  assert.equal(v.secondSlotBonus, 0);
});

test('one run that disagrees is enough to withhold the win', () => {
  const v = compareCuts([run('new', 'old', 9, 6), run('old', 'new', 6, 9), run('old', 'new', 7.6, 7.5)]);
  assert.equal(v.winner, 'tie');
});

test('a run that calls it level withholds the win too, and all level is a stable tie', () => {
  assert.equal(compareCuts([run('new', 'old', 8, 7), run('old', 'new', 7.5, 7.5)]).winner, 'tie');
  const level = compareCuts([run('new', 'old', 7, 7), run('old', 'new', 8, 8)]);
  assert.equal(level.winner, 'tie');
  assert.equal(level.stable, true);
});

test('a small lead is a tie even when every run agrees, and 0.3 is enough', () => {
  assert.equal(compareCuts([run('new', 'old', 7.7, 7.5), run('old', 'new', 7.5, 7.7)]).winner, 'tie');
  assert.equal(compareCuts([run('new', 'old', 7.8, 7.5), run('old', 'new', 7.5, 7.8)]).winner, 'new');
});

test('a lead just under 0.3 is not rounded up into a win', () => {
  assert.equal(compareCuts([run('new', 'old', 8.49, 8.2), run('old', 'new', 8.2, 8.5)]).winner, 'tie');
});

test('each order counts once in the average, however often it was run', () => {
  const v = compareCuts([run('a', 'b', 9, 6), run('a', 'b', 9, 6), run('a', 'b', 9, 6), run('b', 'a', 5, 7)]);
  assert.deepEqual(v.mean, { a: 8, b: 5.5 });
  assert.equal(v.winner, 'a');
});

test('a run with a missing name is refused', () => {
  const bad = (o: object) => o as unknown as Run;
  assert.throws(() => compareCuts([bad({ reviewer: 'x', second: 'old', firstScore: 8, secondScore: 7 }), run('old', 'new', 7, 8)]), /no first/);
  assert.throws(() => compareCuts([bad({ first: 'new', second: 'old', firstScore: 8, secondScore: 7 })]), /no reviewer/);
});

test('mixed reviewers, a third cut, a cut against itself and impossible scores are refused', () => {
  assert.throws(() => compareCuts([run('a', 'b', 7, 8, 'x'), run('b', 'a', 7, 8, 'y')]), /one reviewer/);
  assert.throws(() => compareCuts([run('a', 'b', 7, 8), run('a', 'c', 7, 8)]), /exactly two/);
  assert.throws(() => compareCuts([run('a', 'b', 7, 8), run('a', 'a', 7, 8)]), /itself/);
  assert.throws(() => compareCuts([run('a', 'b', 7, 11)]), /out of range/);
  assert.throws(() => compareCuts([]), /no runs/);
});

test('the standard wording asks for proof of watching, allows a tie and does not say which is newer', () => {
  for (const must of ['processed the audio', 'frames per second', 'say it is a tie', 'not telling you which is newer']) assert.ok(COMPARE_PROMPT.includes(must), must);
  assert.ok(!COMPARE_PROMPT.includes('\u2014'));
});

test('the log claims no win it has not proven', () => {
  const log = JSON.parse(readFileSync('reviews/order-test/log.json', 'utf8')) as { tests: { id: string; verdict: string; runs: Run[] }[] };
  assert.ok(log.tests.length > 0);
  for (const t of log.tests) assert.equal(compareCuts(t.runs).winner, t.verdict, t.id);
});
