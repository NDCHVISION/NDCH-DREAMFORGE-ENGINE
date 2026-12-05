import test from 'node:test';
import assert from 'node:assert/strict';
import { readdirSync, readFileSync, statSync } from 'node:fs';
import { join } from 'node:path';

import { directionApplies, directionProblems, presenceProblems, treatmentShots } from './lib/production-rules.ts';

const v = (...texts: string[]) => texts.map((text, i) => ({ id: `clip ${i + 1}`, text }));

test('rule 4 starts at 038; the 037 SAME IRON draft keeps its plan', () => {
  assert.equal(directionApplies('NDCH_037_SAME_IRON'), false);
  assert.equal(directionApplies('NDCH_038_X'), true);
  assert.deepEqual(directionProblems('NDCH_037_SAME_IRON', v('A key on a table.')), []);
});

test('rule 4: a directed clip passes', () => {
  const directed = v(
    'Slow dolly push-in. She draws back her arm before she strikes the iron; sparks keep drifting after the hammer stops. Lit from below by the gold glow of the forge.',
    'Slow arc left. The cloak settles a beat later than her body as she comes to rest. Low sun through a high window.',
  );
  assert.deepEqual(directionProblems('NDCH_038_X', directed), []);
});

test('rule 4: a clip with no light named fails', () => {
  const p = directionProblems('NDCH_038_X', v('Slow push-in. The rope keeps swinging after he lets go.'));
  assert.equal(p.length, 1);
  assert.match(p[0], /where the light comes from/);
});

test('rule 4: a clip moving at one steady speed fails', () => {
  const p = directionProblems('NDCH_038_X', v('Slow push-in toward a man walking down a hall, warm window light.'));
  assert.equal(p.length, 1);
  assert.match(p[0], /one steady speed/);
});

/** Coded motion (Remotion): no linear moves. Every interpolate() names an easing, or says why it is linear. */
function sources(dir: string): string[] {
  return readdirSync(dir).flatMap((name) => {
    const path = join(dir, name);
    if (statSync(path).isDirectory()) return name === 'node_modules' ? [] : sources(path);
    return /\.(tsx?|jsx?)$/.test(name) ? [path] : [];
  });
}

test('Remotion motion is eased: every interpolate() has an easing or a "linear-ok:" reason', () => {
  const problems: string[] = [];
  for (const file of sources('remotion/src')) {
    const lines = readFileSync(file, 'utf8').split('\n');
    lines.forEach((line, i) => {
      if (!/\binterpolate\(/.test(line) || /^\s*(import|\/\/|\*)/.test(line)) return;
      const call = lines.slice(i, i + 6).join('\n');
      const note = lines.slice(Math.max(0, i - 2), i + 1).join('\n');
      if (!/easing\s*:/.test(call) && !/linear-ok:/.test(note)) problems.push(`${file}:${i + 1}`);
    });
  }
  assert.deepEqual(problems, [], `linear motion reads as cheap; add easing (theme.ease.*) or a "// linear-ok: <reason>" comment (DIRECTION.md)`);
});

test('rule 5: purposeful movement passes', () => {
  assert.deepEqual(
    presenceProblems(v(
      'He walks hard through the rain and throws a combination into the heavy bag; he braces his hands on his knees, then stands.',
      'Slow orbit around a man suspended underwater, gold rings pulsing outward.',
    )),
    [],
  );
});

test('rule 5: dancing and soft poses fail', () => {
  for (const bad of [
    'He dances in the tunnel.',
    'He sways with the beat.',
    'Hands on his head as the drop hits.',
    'He stands with hands on his hips.',
    'He hugs himself.',
    'Arms flung wide under the light.',
    'Head thrown back in the gold.',
  ]) {
    assert.equal(presenceProblems(v(bad)).length, 1, bad);
  }
});

test('rule 5: every FREQ treatment passes', () => {
  const root = 'freq/tracks';
  for (const dir of readdirSync(root)) {
    const path = join(root, dir, 'TREATMENT.md');
    try { statSync(path); } catch { continue; }
    const shots = treatmentShots(readFileSync(path, 'utf8'));
    assert.ok(shots.length > 0, `${path} has no Shots table`);
    assert.deepEqual(presenceProblems(shots), [], path);
  }
});
