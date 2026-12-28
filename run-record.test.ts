import test from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readFileSync, readdirSync } from 'node:fs';
import { runProblems, sendBlock, setAction, type RunRecord } from './lib/run-record.ts';

const at = '2026-12-23T07:00:00.000Z';
const run = (): RunRecord => ({ slug: '038_X', goal: 'g', phase: 'plan', updated: at, by: 'Claude', confirmed: [], rejected: [], next: [], unverified: [], actions: [] });

test('every committed run record is valid', () => {
  for (const f of existsSync('runs') ? readdirSync('runs').filter((x) => x.endsWith('.json')) : []) {
    assert.deepEqual(runProblems(JSON.parse(readFileSync(`runs/${f}`, 'utf8')), f.slice(0, -5)), [], f);
  }
});

test('a confirmed fact needs proof and a rejected idea needs a reason', () => {
  assert.deepEqual(runProblems(run(), '038_X'), []);
  assert.equal(runProblems({ ...run(), confirmed: [{ fact: 'passes', proof: '' }], rejected: [{ idea: 'x', why: '' }] }, '038_X').length, 2);
  assert.match(runProblems(run(), '039_Y').join(), /file name/);
});

test('a post that was sent and never confirmed cannot be sent again until someone looks', () => {
  let r = setAction(run(), 'youtube:post', 'submitted', 'Claude', at);
  assert.throws(() => setAction(r, 'youtube:post', 'submitted', 'Duet', at), /Look on the platform/);
  r = setAction(r, 'youtube:post', 'unknown', 'Claude', at);
  assert.throws(() => setAction(r, 'youtube:post', 'submitted', 'Duet', at), /Look on the platform/);
  assert.throws(() => setAction(r, 'youtube:post', 'planned', 'Duet', at), /Look on the platform/);
  r = setAction(r, 'youtube:post', 'absent', 'Duet', at);
  r = setAction(r, 'youtube:post', 'submitted', 'Duet', at);
  assert.throws(() => setAction(r, 'youtube:post', 'confirmed', 'Duet', at), /ref/);
  r = setAction(r, 'youtube:post', 'confirmed', 'Duet', at, 'https://youtu.be/x');
  assert.throws(() => setAction(r, 'youtube:post', 'submitted', 'Dot', at), /already done/);
  assert.equal(r.actions.length, 1);
  assert.equal(sendBlock(undefined), null);
});
