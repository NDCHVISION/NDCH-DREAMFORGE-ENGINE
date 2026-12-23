import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

import { buildPlanPrompt } from './lib/gemini-preflight.ts';
import {
  classifyShape,
  recentShapes,
  shapeRotationProblems,
  storyCraftNotes,
  storyCraftProblems,
  storyShapeProblems,
  storyShapesApply,
  type BeatMap,
  type ShapeHistoryEntry,
} from './lib/story-shapes.ts';

const history = (JSON.parse(readFileSync('config/story-shapes/history.json', 'utf8')) as { reels: ShapeHistoryEntry[] }).reels;

const map = (f: number[], extra: Partial<Record<keyof BeatMap, object>> = {}): BeatMap => ({
  hook: { fortune: f[0], beat: 'the hit', ...extra.hook },
  build: { fortune: f[1], beat: 'it gets worse', link: 'but', ...extra.build },
  pivot: { fortune: f[2], beat: 'the turn', link: 'but', ...extra.pivot },
  resolution: { fortune: f[3], beat: 'the climb', link: 'therefore', ...extra.resolution },
  mobius_close: { fortune: f[4], beat: 'higher than the start', link: 'therefore', ...extra.mobius_close },
});

test('rule 39 starts at engine 043 (posted 037); 042 SOUNDING keeps its plan', () => {
  assert.equal(storyShapesApply('NDCH_042_SOUNDING'), false);
  assert.equal(storyShapesApply('NDCH_043_X'), true);
  assert.deepEqual(storyShapeProblems({ reel_id: 'NDCH_042_SOUNDING' }), []);
});

test('classifier reads the six arcs and the flat Hamlet line', () => {
  assert.equal(classifyShape([-3, -1, 0, 2, 3]), 'rags_to_riches');
  assert.equal(classifyShape([1, -2, -4, 0, 3]), 'man_in_hole');
  assert.equal(classifyShape([-2, 1, -3, 1, 4]), 'cinderella');
  assert.equal(classifyShape([0, 1, -1, 0, 1]), 'hamlet');
  assert.equal(classifyShape([-1, 2, 4, 1, -2]), 'icarus');
  assert.equal(classifyShape([2, -2, 1, -3, -3]), 'oedipus');
  assert.equal(classifyShape([3, 2, 0, -2, -4]), 'tragedy');
  assert.equal(classifyShape([0, 3, -2, 3, -2]), 'complex');
});

test('a declared shape that matches its beat map passes', () => {
  assert.deepEqual(
    storyShapeProblems({ reel_id: 'NDCH_043_X', story_shape: 'cinderella', beat_map: map([-2, 1, -3, 1, 4]) }),
    [],
  );
});

test('a missing shape or beat map fails from 043', () => {
  const p = storyShapeProblems({ reel_id: 'NDCH_043_X' });
  assert.ok(p.some((x) => /story_shape is required/.test(x)));
  assert.ok(p.some((x) => /beat_map is required/.test(x)));
});

test('a beat map that reads as another shape fails', () => {
  const p = storyShapeProblems({ reel_id: 'NDCH_043_X', story_shape: 'cinderella', beat_map: map([1, -2, -4, 0, 3]) });
  assert.equal(p.length, 1);
  assert.match(p[0], /reads as man_in_hole/);
});

test('beats join with but or therefore, never "and then"', () => {
  const noLink = map([-2, 1, -3, 1, 4]);
  delete noLink.pivot.link;
  assert.ok(storyShapeProblems({ reel_id: 'NDCH_043_X', story_shape: 'cinderella', beat_map: noLink }).some((x) => /pivot.link/.test(x)));
  const andThen = map([-2, 1, -3, 1, 4], { build: { beat: 'she walks and then stops' } });
  assert.ok(storyShapeProblems({ reel_id: 'NDCH_043_X', story_shape: 'cinderella', beat_map: andThen }).some((x) => /and then/.test(x)));
});

test('hamlet needs its reframe beat; dark endings need a reason', () => {
  assert.ok(storyShapeProblems({ reel_id: 'NDCH_043_X', story_shape: 'hamlet', beat_map: map([0, 1, -1, 0, 1]) }).some((x) => /reframe/.test(x)));
  assert.deepEqual(
    storyShapeProblems({ reel_id: 'NDCH_043_X', story_shape: 'hamlet', beat_map: map([0, 1, -1, 0, 1], { pivot: { reframe: true } }) }),
    [],
  );
  assert.ok(storyShapeProblems({ reel_id: 'NDCH_043_X', story_shape: 'icarus', beat_map: map([-1, 2, 4, 1, -2]) }).some((x) => /dark_end_reason/.test(x)));
});

test('rotation: never the same shape twice in a row, at most 2 in any 5', () => {
  assert.equal(shapeRotationProblems('man_in_hole', ['man_in_hole']).length, 1);
  assert.equal(shapeRotationProblems('cinderella', ['man_in_hole', 'cinderella', 'cinderella', 'x' as never]).length, 1);
  assert.deepEqual(shapeRotationProblems('hamlet', ['man_in_hole', 'man_in_hole', 'rags_to_riches', 'man_in_hole']), []);
});

test('history: every back-read shape matches its fortunes and posting numbers run 023-036 unbroken', () => {
  history.forEach((h, i) => {
    assert.equal(classifyShape(h.fortune), h.shape, `${h.posting_number} ${h.title}`);
    assert.equal(h.posting_number, String(23 + i).padStart(3, '0'));
  });
});

test('back-test: the rule would have caught 036 SOUNDING (third man_in_hole in a row)', () => {
  const sounding = history.find((h) => h.posting_number === '036')!;
  const recent = recentShapes('036', history.filter((h) => h.posting_number !== '036'));
  const p = shapeRotationProblems(sounding.shape, recent);
  assert.ok(p.some((x) => /again/.test(x)));
  assert.ok(p.some((x) => /of the last 5/.test(x)));
});

test('next reel (posted 037): man_in_hole is blocked, hamlet and cinderella are open', () => {
  const recent = recentShapes('037', history);
  assert.ok(shapeRotationProblems('man_in_hole', recent).length > 0);
  assert.deepEqual(shapeRotationProblems('hamlet', recent), []);
  assert.deepEqual(shapeRotationProblems('cinderella', recent), []);
});

const craft = {
  reel_id: 'NDCH_044_X',
  obstacle: 'the wind takes every plank he lays',
  turn_moment: { segment: 'pivot', moment: 'he stops looking back' },
};

test('rule 39 points 6 to 8 start at engine 044; 043 MAYBE keeps its plan', () => {
  assert.deepEqual(storyCraftProblems({ reel_id: 'NDCH_043_MAYBE' }), []);
  assert.equal(storyCraftNotes({ reel_id: 'NDCH_043_MAYBE' }), '');
  assert.equal(storyCraftProblems({ reel_id: 'NDCH_044_X' }).length, 2);
  assert.deepEqual(storyCraftProblems(craft), []);
});

test('the turn is one instant after the hook, on the reframe beat when there is one', () => {
  const at = (segment: string, extra = {}) => storyCraftProblems({ ...craft, turn_moment: { segment, moment: 'x' }, ...extra });
  assert.match(at('hook').join(), /never the hook/);
  assert.match(at('middle').join(), /turn_moment is required/);
  const beat_map = { resolution: { reframe: true } };
  assert.match(at('pivot', { beat_map }).join(), /turns once/);
  assert.deepEqual(at('resolution', { beat_map }), []);
});

test('a danger seen first is optional, and lands after it is shown', () => {
  const k = (shown_in: string, lands_in: string, danger = 'the rope frays') => storyCraftProblems({ ...craft, viewer_knows_first: { danger, shown_in, lands_in } });
  assert.deepEqual(k('build', 'resolution'), []);
  assert.match(k('pivot', 'pivot').join(), /later segment/);
  assert.match(k('pivot', 'build').join(), /later segment/);
  assert.match(k('build', 'end').join(), /needs danger/);
  assert.match(k('build', 'pivot', ' ').join(), /needs danger/);
  assert.match(storyCraftProblems({ ...craft, viewer_knows_first: null }).join(), /needs danger/);
});

test('the Gemini plan prompt carries the obstacle, the turn, the danger and the lines-to-cut question', () => {
  const p = buildPlanPrompt({ ...craft, viewer_knows_first: { danger: 'the rope frays', shown_in: 'build', lands_in: 'resolution' } }, 'concept');
  for (const s of ['the wind takes every plank', 'he stops looking back (pivot)', 'the rope frays (shown in build', 'only repeat what the picture']) assert.ok(p.includes(s), s);
  assert.match(buildPlanPrompt({ reel_id: 'NDCH_044_X' }, 'concept'), /not written yet; propose one/);
});
