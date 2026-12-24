import { test } from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readFileSync, readdirSync } from 'node:fs';
import { join } from 'node:path';

const FILES = ['customers.md', 'failed.md', 'offers.md', 'opinions.md', 'start-here.md', 'voice.md'];
const read = (f: string) => readFileSync(join('brain', f), 'utf8');

test('brain/ holds exactly its six files', () => {
  assert.deepEqual(readdirSync('brain').sort(), FILES);
});

test('each brain file stays short and has no em dash', () => {
  for (const f of FILES) {
    const text = read(f);
    assert.ok(text.trimEnd().split('\n').length < 60, `${f} must stay under 60 lines; replace old lines instead of adding`);
    assert.ok(!/[\u2014\u2015]/u.test(text), `${f} has an em dash`);
  }
});

test('repo files named in brain/ exist', () => {
  for (const f of FILES) {
    for (const [, path] of read(f).matchAll(/`([\w./-]+\.(?:md|json))`/g)) {
      assert.ok(existsSync(path) || existsSync(join('brain', path)), `${f} points to missing ${path}`);
    }
  }
});

test('AGENTS.md sends every assistant to the brain first', () => {
  assert.match(readFileSync('AGENTS.md', 'utf8'), /brain\/start-here\.md/);
});
