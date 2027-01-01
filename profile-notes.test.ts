import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { lintCopy } from './lib/copy-lint.js';
import { loadNotes, NOTE_MAX, noteFor } from './lib/profile-notes.js';

const plan = loadNotes();
const sends = (JSON.parse(readFileSync('posts/sends.json', 'utf8')) as {
  sends: { posting: string; title: string; send_on: string; note: string; astra: string; status: string; owner_override?: string }[];
}).sends;

test('every note line fits the bubble, is unique and passes the copy rules', () => {
  assert.equal(new Set(plan.lines.map((l) => l.toLowerCase())).size, plan.lines.length);
  for (const line of plan.lines) {
    assert.ok([...line].length <= NOTE_MAX, `too long: ${line}`);
    assert.deepEqual(lintCopy(line).errors, [], line);
  }
});

test('a line holds for two days, then the next one takes over, and the list ends cleanly', () => {
  assert.equal(noteFor(plan, plan.start)?.index, 0);
  assert.equal(noteFor(plan, '2026-12-29')?.index, 0);
  assert.equal(noteFor(plan, '2026-12-30')?.index, 1);
  assert.equal(noteFor(plan, '2026-12-27'), undefined);
  assert.equal(noteFor(plan, '2030-01-01'), undefined);
});

test('every send note names its reel, passes the copy rules and records its Astra check', () => {
  for (const s of sends) {
    assert.ok(s.note.startsWith(`${s.posting ? `${s.posting} | ` : ''}${s.title}. `), s.title);
    assert.ok(s.note.endsWith('? 💪'), s.posting);
    assert.match(s.astra, /Astra 6\.3/);
    assert.deepEqual(lintCopy(s.note).errors, [], s.posting);
  }
});

test('never more than two sends in any seven days, unless the owner asked for that one', () => {
  const days = sends.filter((s) => s.status !== 'skipped' && !s.owner_override).map((s) => Date.parse(s.send_on) / 86_400_000).sort((a, b) => a - b);
  for (let i = 2; i < days.length; i++) assert.ok(days[i] - days[i - 2] >= 7, 'too many sends in one week');
});
