import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { PREFLIGHT_PASS_BAR, buildPlanPrompt, planSha256, preflightProblems, viewerProblems } from './lib/gemini-preflight.ts';

const ok = { score: 9.1, round: 2, open_blockers: 0, report: 'reviews/038_X/plan-concept-round-2.md', plan_sha256: planSha256({ reel_id: 'NDCH_044_X' }) };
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

test('rule 42: a pass belongs to one version of the plan', () => {
  const pass = { concept: ok, board: ok };
  assert.match(preflightProblems(seed({ concept: 'a new idea', gemini_preflight: pass }), yes).join(' '), /different version/);
  assert.deepEqual(preflightProblems(seed({ music_volume: 3, gemini_preflight: pass }), yes), []);
  const unsigned = { ...ok, plan_sha256: undefined };
  assert.match(preflightProblems(seed({ gemini_preflight: { concept: unsigned, board: ok } }), yes).join(' '), /plan_sha256 is missing/);
  const changed = { ...ok, changed_since: 'Took the two minor notes on shot three.' };
  assert.deepEqual(preflightProblems(seed({ concept: 'b', gemini_preflight: { concept: changed, board: changed } }), yes), []);
  assert.equal(preflightProblems(seed({ concept: 'b', gemini_preflight: { concept: { ...ok, changed_since: 'minor' }, board: changed } }), yes).length, 1);
});

test('rule 42: key order does not change the fingerprint', () => {
  const a = { hook: { text: 'x', visual: 'y' } };
  const b = { hook: { visual: 'y', text: 'x' } };
  assert.equal(planSha256(seed({ segments: a })), planSha256(seed({ segments: b })));
});

test('rule 42: the feeling, the want and the stake are written first and reach the reviewer', () => {
  assert.equal(viewerProblems(seed({})).length, 3);
  assert.deepEqual(viewerProblems({ reel_id: 'NDCH_043_MAYBE' }), []);
  const viewer = { feel: 'defiance', want: 'to reach the ridge', stake: 'the light goes out' };
  assert.deepEqual(viewerProblems(seed({ viewer })), []);
  const p = buildPlanPrompt(seed({ viewer }), 'concept');
  for (const v of Object.values(viewer)) assert.ok(p.includes(v));
  assert.match(p, /GUESS TEST/);
});

test('rule 42: changing the obstacle, the turn or the danger seen first after a pass needs a new review', () => {
  const plan = {
    obstacle: 'the wind takes every plank he lays',
    turn_moment: { segment: 'pivot', moment: 'he stops looking back' },
    viewer_knows_first: { danger: 'the rope frays', shown_in: 'build', lands_in: 'resolution' },
  };
  const pass = { ...ok, plan_sha256: planSha256(seed(plan)) };
  const problems = (extra: object) => preflightProblems(seed({ ...plan, ...extra, gemini_preflight: { concept: pass, board: pass } }), yes);
  assert.deepEqual(problems({}), []);
  for (const change of [
    { obstacle: 'nobody is coming' },
    { turn_moment: { segment: 'resolution', moment: 'he stops looking back' } },
    { viewer_knows_first: { ...plan.viewer_knows_first, danger: 'the storm turns' } },
    { viewer_knows_first: undefined },
  ]) assert.match(problems(change).join(' '), /passed a different version/);
});
