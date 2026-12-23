import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { PREFLIGHT_PASS_BAR, buildPlanPrompt, preflightProblems } from './lib/gemini-preflight.ts';

const ok = { score: 9.1, round: 2, open_blockers: 0, report: 'reviews/038_X/plan-concept-round-2.md' };
const seed = (extra: object) => ({ reel_id: 'NDCH_044_X', ...extra });
const yes = () => true;

test('rule 42 starts at engine 044 and the bar is 9', () => {
  assert.equal(PREFLIGHT_PASS_BAR, 9);
  assert.deepEqual(preflightProblems({ reel_id: 'NDCH_043_MAYBE' }, yes), []);
  assert.equal(preflightProblems(seed({}), yes).length, 2);
});

test('rule 42: a plan passed at both stages builds', () => {
  assert.deepEqual(preflightProblems(seed({ gemini_preflight: { concept: ok, board: ok } }), yes), []);
});

test('rule 42: a low score, open blocker, missing report or bad path stops the build', () => {
  const p = (concept: object, exists = yes) => preflightProblems(seed({ gemini_preflight: { concept, board: ok } }), exists).join(' ');
  assert.match(p({ ...ok, score: 8.9 }), /score is 8\.9/);
  assert.match(p({ ...ok, open_blockers: 1 }), /open_blockers/);
  assert.match(p({ ...ok, round: 4 }), /round must be/);
  assert.match(p({ ...ok, report: 'reviews/../x.md' }), /report must be/);
  assert.match(p(ok, () => false), /report not found/);
});

test('rule 42: a waiver needs a real reason', () => {
  assert.equal(preflightProblems(seed({ gemini_preflight_waiver: 'skip' }), yes).length, 1);
  assert.deepEqual(preflightProblems(seed({ gemini_preflight_waiver: 'Owner approved the 8.7 plan after round 3.' }), yes), []);
});

test('rule 42: the prompt carries every line, shot time and the 4 second hold limit', () => {
  const s = JSON.parse(readFileSync('reels/express/drafts/NDCH_043_MAYBE.json', 'utf8'));
  const p = buildPlanPrompt(s, 'concept');
  for (const seg of Object.values(s.segments) as { text: string }[]) assert.ok(p.includes(seg.text));
  assert.match(p, /over 4 seconds/);
  assert.match(buildPlanPrompt(s, 'board'), /animatic/);
});
