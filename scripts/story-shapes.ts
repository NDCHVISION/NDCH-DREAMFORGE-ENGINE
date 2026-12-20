/**
 * Rule 39 report (DIRECTION.md): the shape of every posted reel, and which shapes are
 * open for the next one.
 *
 *   npm run story:shapes            history, counts, and what the next reel may use
 *   npm run story:shapes -- 037     what posted 037 may use
 */
import { readdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';

import { STORY_SHAPES, isStoryShape, recentShapes, shapeRotationProblems, type ShapeHistoryEntry, type StoryShape } from '../lib/story-shapes.ts';

const history = (JSON.parse(readFileSync('config/story-shapes/history.json', 'utf8')) as { reels: ShapeHistoryEntry[] }).reels;
const dir = join('reels', 'express', 'seeds');
const seeds = readdirSync(dir)
  .filter((f) => f.endsWith('.json'))
  .map((f) => JSON.parse(readFileSync(join(dir, f), 'utf8')) as { reel_id: string; episode_name: string; posting_number?: string | null; story_shape?: unknown });

const rows = new Map<number, { title: string; shape: StoryShape; from: string }>();
for (const h of history) rows.set(Number(h.posting_number), { title: h.title, shape: h.shape, from: 'history' });
for (const s of seeds) {
  if (typeof s.posting_number === 'string' && isStoryShape(s.story_shape)) {
    rows.set(Number(s.posting_number), { title: s.episode_name, shape: s.story_shape, from: 'seed' });
  }
}
const numbers = [...rows.keys()].sort((a, b) => a - b);
const next = process.argv[2] ?? String((numbers[numbers.length - 1] ?? 0) + 1).padStart(3, '0');

console.log('POSTED  TITLE           SHAPE');
for (const n of numbers) {
  const r = rows.get(n)!;
  console.log(`${String(n).padStart(3, '0')}     ${r.title.padEnd(15)} ${r.shape}${r.from === 'seed' ? '' : ' *'}`);
}
console.log('* read from the seed\'s emotional_arc (config/story-shapes/history.json)\n');

const counts = new Map<string, number>();
for (const n of numbers) counts.set(rows.get(n)!.shape, (counts.get(rows.get(n)!.shape) ?? 0) + 1);
console.log('COUNTS ' + Object.keys(STORY_SHAPES).map((k) => `${k} ${counts.get(k) ?? 0}`).join(' | '));

const recent = recentShapes(next, history, seeds);
console.log(`\nNEXT (posted ${next}), after ${recent.filter(Boolean).join(', ')}:`);
for (const shape of Object.keys(STORY_SHAPES) as StoryShape[]) {
  const p = shapeRotationProblems(shape, recent);
  console.log(`  ${p.length ? 'blocked' : 'open   '} ${shape.padEnd(15)} ${STORY_SHAPES[shape]}${p.length ? `  (${p.join('; ')})` : ''}`);
}
