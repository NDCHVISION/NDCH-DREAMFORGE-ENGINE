import { test } from 'node:test';
import assert from 'node:assert/strict';
import { FLASH_H, FLASH_W, flashCheck, luminance } from './lib/flash-check.ts';

const film = (paint: (f: number, x: number, y: number) => number, n = 60) =>
  Array.from({ length: n }, (_, f) => Float32Array.from({ length: FLASH_W * FLASH_H }, (_, i) => paint(f, i % FLASH_W, Math.floor(i / FLASH_W))));

test('a five-a-second strobe fails', () => {
  const r = flashCheck(film((f) => (f % 6 < 3 ? 0.6 : 0.02)), 30);
  assert.equal(r.ok, false);
  assert.ok(r.worst >= 4.5 && r.worst <= 5.5, String(r.worst));
  assert.ok(r.windows.length >= 1);
});
test('two flashes a second pass', () => {
  assert.equal(flashCheck(film((f) => (f % 15 < 7 ? 0.6 : 0.02)), 30).ok, true);
});
test('the same strobe in a small corner passes: it covers under a quarter of the area', () => {
  assert.equal(flashCheck(film((f, x, y) => (x < 20 && y < 25 && f % 6 < 3 ? 0.6 : 0.02)), 30).ok, true);
});
test('a fast bar sweeping bright paper counts, a still picture does not', () => {
  assert.equal(flashCheck(film((f, x) => (Math.abs(x - 54 - 60 * Math.sin((f * 2 * Math.PI) / 7)) < 22 ? 0.15 : 0.7)), 30).ok, false);
  assert.equal(flashCheck(film((_, x) => (x < 50 ? 0.1 : 0.7)), 30).ok, true);
});
test('swings between two very bright tones are not flashes', () => {
  assert.equal(flashCheck(film((f) => (f % 6 < 3 ? 0.98 : 0.84)), 30).ok, true);
});
test('luminance of black, white and mid grey', () => {
  const l = luminance(Uint8Array.from([0, 0, 0, 255, 255, 255, 128, 128, 128]));
  assert.ok(l[0] === 0 && Math.abs(l[1] - 1) < 1e-4 && Math.abs(l[2] - 0.2159) < 1e-3);
});
