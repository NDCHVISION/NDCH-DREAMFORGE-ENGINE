import test from 'node:test';
import assert from 'node:assert/strict';

import { parseAiClipPlan, selectAiClips, aiClipsCost, aiClipFileName } from './lib/realms-ai-plan.ts';

const img = 'realms/tracks/001_ABUNDANCE/ai/stills/s01.jpg';
const plan = (over: Record<string, unknown> = {}) => ({
  id: 'REALMS_001_A',
  model: 'gen4_turbo',
  ratio: '720:1280',
  clips: [
    { clip: 1, image: img, prompt: 'Slow push in.', duration: 10 },
    { clip: 2, image: img, prompt: 'Rain runs down the glass.', duration: 5, seed: 7 },
  ],
  ...over,
});

test('REALMS clip plan parses, selects and costs', () => {
  const p = parseAiClipPlan(plan());
  assert.equal(aiClipsCost(p, p.clips), 75);
  assert.deepEqual(selectAiClips(p, '2').map((c) => c.clip), [2]);
  assert.equal(selectAiClips(p, '').length, 2);
  assert.equal(aiClipFileName(p.id, 2), 'REALMS_001_A_clip02.mp4');
  assert.equal(aiClipsCost(parseAiClipPlan(plan({ model: 'gen4.5' })), p.clips), 180);
});

test('REALMS clip plan rejects bad entries', () => {
  assert.throws(() => parseAiClipPlan(plan({ id: 'NDCH_1' })), /id/);
  assert.throws(() => parseAiClipPlan(plan({ ratio: '1080:1920' })), /ratio/);
  assert.throws(() => parseAiClipPlan(plan({ clips: [{ clip: 1, image: '../x.jpg', prompt: 'x', duration: 10 }] })), /image/);
  assert.throws(() => parseAiClipPlan(plan({ clips: [{ clip: 1, image: img, prompt: 'x', duration: 7 }] })), /duration/);
  assert.throws(() => parseAiClipPlan(plan({ clips: [{ clip: 1, image: img, prompt: ' ', duration: 5 }] })), /empty/);
  assert.throws(() => selectAiClips(parseAiClipPlan(plan()), '3'), /no clip 3/);
  assert.throws(() => parseAiClipPlan(plan({ id: 'ART_X', clips: [{ clip: 1, image: 'assets/x.jpg', prompt: 'x', duration: 5 }] })), /image/);
});

test('art reels use the same clip plan under art/<name>/ai/', () => {
  const p = parseAiClipPlan(plan({ id: 'ART_ASCENT', clips: [{ clip: 1, image: 'art/ascent/ai/ascent_01_916.jpg', prompt: 'x', duration: 5 }] }));
  assert.equal(aiClipFileName(p.id, 1), 'ART_ASCENT_clip01.mp4');
});
