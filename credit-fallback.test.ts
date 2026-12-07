import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { stripReferenceTags, stillsPlanToFreeGen, FREE_FALLBACK_HINT } from './lib/credit-fallback.ts';
import { assertSufficientRunwayCredits } from './lib/runway-resilience.ts';

test('reference tags drop out of a free prompt', () => {
  assert.equal(stripReferenceTags('Low angle on the walkway of @master: the man from @face, warm brown skin.'),
    'Low angle on the walkway: the man, warm brown skin.');
  assert.equal(stripReferenceTags('Directly overhead, high above the centre of @master: x'), 'Directly overhead, high above the centre: x');
});

test('a stills plan converts to a FLUX request at 9:16', () => {
  const plan = JSON.parse(readFileSync('reels/express/stills/NDCH_041_BACKWASH.json', 'utf8'));
  const req = stillsPlanToFreeGen(plan, '0,3');
  assert.equal(req.jobs.length, 2);
  for (const j of req.jobs) {
    assert.equal(j.engine, 'image-flux');
    assert.deepEqual([j.width, j.height], [768, 1344]);
    assert.ok(!j.prompt.includes('@'), j.prompt);
  }
});

test('free_context and free_prompt shape the converted prompts', () => {
  const plan = {
    reel_id: 'NDCH_099_TEST', model: 'gen4_image', ratio: '1080:1920', free_context: 'A black room.',
    stills: [
      { clip: 0, variants: 1, master: true, prompt: 'A black room, empty.' },
      { clip: 1, variants: 2, references: [{ tag: 'master', path: 'reels/express/stills/refs/NDCH_099_master.jpg' }], prompt: 'The wall of @master.' },
      { clip: 2, variants: 1, references: [{ tag: 'master', path: 'reels/express/stills/refs/NDCH_099_master.jpg' }], prompt: 'x @master', free_prompt: 'Own words.' },
    ],
  } as never;
  const req = stillsPlanToFreeGen(plan);
  assert.equal(req.jobs[0].prompt, 'A black room, empty.');
  assert.equal(req.jobs[1].prompt, 'A black room. The wall.');
  assert.equal(req.jobs[1].takes, 2);
  assert.equal(req.jobs[2].prompt, 'Own words.');
});

test('a converted prompt that loses its casting words is refused', () => {
  const plan = {
    reel_id: 'NDCH_099_TEST', model: 'gen4_image', ratio: '1080:1920',
    stills: [{ clip: 1, variants: 1, references: [], prompt: 'A man stands.' }],
  } as never;
  assert.throws(() => stillsPlanToFreeGen(plan), /casting/);
});

test('a Runway preflight failure names the free routes', () => {
  assert.throws(() => assertSufficientRunwayCredits(10, 480), (e: Error) => e.message.includes('OUT_OF_CREDITS.md') && e.message.includes('FLUX'));
  assert.match(FREE_FALLBACK_HINT, /video-wan/);
});
