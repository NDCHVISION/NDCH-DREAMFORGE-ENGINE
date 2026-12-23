import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { MOVES, SIGNATURES, directingProblems, openSignatures, type DirectedReel } from './lib/directing.ts';

const { reels } = JSON.parse(readFileSync('config/directing/history.json', 'utf8')) as { reels: DirectedReel[] };
const seed = (directing: unknown, posting_number = '038', reel_id = 'NDCH_044_X') => ({ reel_id, posting_number, segments: { hook: { text: 'The rope held. You let go.' } }, directing });
const good = { signature: 'unsteady', because: 'The rope line is about losing your footing', moves: ['sway', 'step_in'], moments: [{ on: 'You let go.', what: 'the horizon tips' }] };
const why = (d: object, n?: string) => directingProblems(seed({ ...good, ...d }, n), reels).join(' | ');

test('rule 43 starts at engine 044; the history uses known ideas and moves, with no early repeat', () => {
  assert.deepEqual(directingProblems(seed(undefined, '037', 'NDCH_043_MAYBE'), reels), []);
  for (const r of reels) { assert.ok(r.signature in SIGNATURES); assert.ok(r.moves.every((m) => MOVES.includes(m))); }
  assert.equal(new Set(reels.map((r) => r.signature)).size, reels.length);
});
test('rule 43: a directed reel passes', () => assert.equal(why({}), ''));
test('rule 43: an idea used in the last four reels is refused, then allowed again', () => {
  assert.match(why({ signature: 'heartbeat' }), /heartbeat was the idea of 034/);
  assert.equal(why({ signature: 'heartbeat' }, '039'), '');
  assert.ok(!openSignatures('038', reels).includes('echo_light'));
});
test('rule 43: neighbours may share two moves, not three', () => {
  assert.match(why({ moves: ['weight', 'reveal', 'creep'] }, '037'), /shares weight, reveal, creep with 036/);
  assert.equal(why({ moves: ['weight', 'reveal', 'sway'] }, '037'), '');
});
test('rule 43: the idea must come from the script and stay a peak', () => {
  assert.match(why({ moments: [{ on: 'words nobody says', what: 'x' }] }), /not in the script/);
  assert.match(why({ because: 'looks cool' }), /because/);
  assert.match(why({ moments: Array(4).fill(good.moments[0]) }), /gimmick/);
});
