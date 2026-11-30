import { test } from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readdirSync } from 'node:fs';
import { join } from 'node:path';
import { linesBetween, loadSongMap, nearestDownbeat, sectionAt, unverifiedLines, validateSongMap } from './lib/songmap.ts';

const TRACKS = 'realms/tracks';
const maps = readdirSync(TRACKS).map((t) => join(TRACKS, t, 'mv', 'songmap.json')).filter(existsSync);

test('every committed song map is valid', () => {
  assert.ok(maps.length >= 1, 'expected at least the 001 Abundance song map');
  for (const p of maps) assert.deepEqual(validateSongMap(loadSongMap(p), p), []);
});

test('001 Abundance: measured structure matches the render orders', () => {
  const m = loadSongMap(join(TRACKS, '001_ABUNDANCE', 'mv', 'songmap.json'));
  const line = (text: string, n = 0) => m.lines.filter((l) => l.text.startsWith(text))[n];
  // DUET_ORDERS: verse 2 at 1:54, "Open the door" at 3:36, the key-change final chorus at 3:42
  assert.ok(Math.abs(line("Someone's asking").start - 114) < 2);
  assert.ok(Math.abs(line('Open the door.').start - 216) < 2);
  assert.ok(Math.abs(line('This is abundance', 2).start - 222) < 2);
  assert.equal(sectionAt(m, 200)?.label, 'bridge');
  assert.equal(sectionAt(m, 80)?.label, 'chorus');
  // only the whispered intro line is unverified
  assert.deepEqual(unverifiedLines(m).map((l) => l.text), ['Light on the glass...']);
});

test('helpers: nearest downbeat and lines in a cut', () => {
  const m = loadSongMap(join(TRACKS, '001_ABUNDANCE', 'mv', 'songmap.json'));
  const d = nearestDownbeat(m, 114);
  assert.ok(m.downbeats.includes(d) && Math.abs(d - 114) < 2);
  const short = linesBetween(m, 211, 270);            // the Short cut: 3:31 to 4:30
  assert.equal(short[0].text, 'Open the door.');
  assert.ok(short.every((l) => l.start >= 211 && l.start < 270));
});

test('validator catches broken maps', () => {
  const m = loadSongMap(join(TRACKS, '001_ABUNDANCE', 'mv', 'songmap.json'));
  const bad = structuredClone(m);
  bad.lines[3].start = bad.lines[2].start - 5;
  bad.lines[5].words.pop();
  bad.sections[1].label = 'drop';
  bad.stats.words_on_voice = 0.5;
  const errs = validateSongMap(bad);
  for (const want of ['starts before', 'timed words for', 'unknown label', 'sit on the vocal']) assert.ok(errs.some((x) => x.includes(want)), want);
});
