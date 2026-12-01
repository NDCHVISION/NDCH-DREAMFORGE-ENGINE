import test from 'node:test';
import assert from 'node:assert/strict';

import { readdirSync, readFileSync } from 'node:fs';

import { cameraProblems, continuityProblems, postingNumberProblems, preflightBudget, rulesApply } from './lib/production-rules.ts';
import { parseStillsPlan } from './lib/stills-plan.ts';

test('production rules start at 037; earlier reels are untouched', () => {
  assert.equal(rulesApply('NDCH_036_RECEPTION'), false);
  assert.equal(rulesApply('NDCH_037_X'), true);
  assert.equal(rulesApply('whatever'), false);
});

test('rule 1: from 037 the preflight covers every clip the reel still needs', () => {
  assert.deepEqual(preflightBudget('NDCH_033_BEARING', 60, 300), { cost: 60, scope: 'run' });
  assert.deepEqual(preflightBudget('NDCH_037_X', 60, 300), { cost: 300, scope: 'reel' });
  assert.deepEqual(preflightBudget('NDCH_037_X', 60, 300, true), { cost: 60, scope: 'run' });
  assert.deepEqual(preflightBudget('NDCH_037_X', 300, 300), { cost: 300, scope: 'run' });
});

test('rule 2: from 037 every still references its own master and nothing from another reel', () => {
  const master = { path: 'reels/express/stills/refs/NDCH_037_master.jpg' };
  assert.deepEqual(continuityProblems('NDCH_037_X', 2, [master]), []);
  assert.deepEqual(continuityProblems('NDCH_037_X', 2, [master, { path: 'reels/express/stills/approved/NDCH_037_clip01.jpg' }]), []);
  assert.match(continuityProblems('NDCH_037_X', 2, [])[0], /master plate/);
  assert.match(continuityProblems('NDCH_037_X', 2, [{ path: 'reels/express/stills/approved/NDCH_037_clip01.jpg' }])[0], /master plate/);
  const foreign = continuityProblems('NDCH_037_X', 3, [master, { path: 'reels/express/stills/approved/NDCH_033_clip04.jpg' }]);
  assert.equal(foreign.length, 1);
  assert.match(foreign[0], /only NDCH_037's own/);
  assert.deepEqual(continuityProblems('NDCH_033_BEARING', 4, [{ path: 'reels/express/stills/approved/NDCH_031_hall.jpg' }]), []);
});

test('rule 2 is enforced when a stills plan is parsed', () => {
  const plan = (refs: { tag: string; path: string }[]) => ({
    reel_id: 'NDCH_037_X',
    model: 'gen4_image',
    ratio: '1080:1920',
    stills: [{ clip: 1, variants: 1, prompt: `An empty stone room ${refs.map((r) => `@${r.tag}`).join(' ')}`, references: refs }],
  });
  assert.throws(() => parseStillsPlan(plan([])), /master plate/);
  assert.doesNotThrow(() => parseStillsPlan(plan([{ tag: 'master', path: 'reels/express/stills/refs/NDCH_037_master.jpg' }])));
});

test('rule 3: from 037 every clip names its camera and at most one clip holds it still', () => {
  const v = (...texts: string[]) => texts.map((text, i) => ({ id: `clip ${i + 1}`, text }));
  const moving = v(
    'Slow dolly push-in, already moving on the first frame, toward his hands.',
    'Slow arc to the left around her, revealing a doorway of gold light.',
    'The camera trucks right past a stone column.',
    'Slow crane up and pull back, revealing the colonnade.',
    'Locked camera. The camera remains still as he walks into the light.',
  );
  assert.deepEqual(cameraProblems('NDCH_037_X', moving), []);

  const unnamed = cameraProblems('NDCH_037_X', v('A boy knocks on a closed door, then waits.'));
  assert.equal(unnamed.length, 1);
  assert.match(unnamed[0], /doesn't say what the camera does/);

  // 036 RECEPTION's shape: three held shots.
  const held = cameraProblems(
    'NDCH_037_X',
    v('Locked camera. He knocks.', 'The camera follows slowly behind him.', 'Camera holds still, soft daylight.', 'Camera holds still. He walks through.'),
  );
  assert.equal(held.length, 1);
  assert.match(held[0], /held still in 3 clips/);

  // Earlier reels keep the plans they were made with.
  assert.deepEqual(cameraProblems('NDCH_036_RECEPTION', v('Locked camera.', 'Camera holds still.', 'A door.')), []);
});

test('numbering: every seed states its posted number, and 023-028 were never produced', () => {
  // docs/NUMBERING.md. Engine 023-028 were written but never produced, so from
  // 029 AXIOM the engine number runs 6 ahead of the posted one.
  const dir = 'reels/express/seeds';
  for (const file of readdirSync(dir).filter((f) => f.endsWith('.json'))) {
    const seed = JSON.parse(readFileSync(`${dir}/${file}`, 'utf8')) as { reel_id: string; posting_number?: string | null };
    const n = Number(seed.reel_id.match(/^NDCH_(\d+)/)![1]);
    if (n >= 23 && n <= 28) {
      assert.equal(seed.posting_number, null, `${file}: never produced, so no posted number`);
    } else {
      const expected = String(n <= 22 ? n : n - 6).padStart(3, '0');
      assert.equal(seed.posting_number, expected, `${file}: posts as ${expected}`);
    }
  }
});

test('numbering: from engine 037 a seed must carry its posted number', () => {
  assert.deepEqual(postingNumberProblems('NDCH_036_RECEPTION', undefined), []);
  assert.deepEqual(postingNumberProblems('NDCH_037_X', '031'), []);
  assert.equal(postingNumberProblems('NDCH_037_X', undefined).length, 1);
  assert.equal(postingNumberProblems('NDCH_037_X', '31').length, 1);
});
