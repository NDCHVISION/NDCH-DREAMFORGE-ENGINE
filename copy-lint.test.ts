import { test } from 'node:test';
import assert from 'node:assert/strict';
import { fixCopy, lintCopy, strayInvisibles } from './lib/copy-lint.ts';
import { captionCopyCheck, CHECKS } from './lib/release-gate.ts';
import { ARTIFACTS_DIR, copyLintErrors, loadPosts, validatePost, FREQ_DIR, REALMS_DIR, type ReelPost } from './lib/post-kit.ts';

const rules = (t: string) => lintCopy(t).errors.map((e) => e.rule);

test('hard rules: em dash, spaced en dash, invisibles, banned phrases', () => {
  assert.deepEqual(rules('Clarity comes second. Movement comes first. 💪'), []);
  assert.deepEqual(rules('The map draws itself — behind the one who moves.'), ['em-dash']);
  assert.deepEqual(rules('SOUNDING\n—\n036'), ['em-dash']);
  assert.deepEqual(rules('Hold on – it gets worse.'), ['en-dash']);
  assert.deepEqual(rules('Weeks 5–10 of the year'), [], 'an en dash in a range is fine');
  assert.deepEqual(rules('Quiet​ room'), ['invisible']);
  assert.deepEqual(rules('﻿Quiet room'), ['invisible']);
  assert.deepEqual(rules('Cut through the noise.'), ['banned-phrase']);
  assert.deepEqual(rules('Do the work.'), ['banned-phrase']);
  assert.deepEqual(rules('The workday ends. Noisy room.'), [], 'only the whole words');
});

test('emoji sequences keep their joiners', () => {
  assert.deepEqual(strayInvisibles('💪🏾 ❤️‍🔥 👨‍👩‍👧 🏴󠁧󠁢󠁳󠁣󠁴󠁿'), []);
  assert.equal(strayInvisibles('a‍b').length, 1, 'a joiner between letters is stray');
});

test('warnings come from the slop lexicon and never block', () => {
  const r = lintCopy('Unlock your potential and embark on a transformative journey. Follow for more.');
  assert.deepEqual(r.errors, []);
  for (const want of ['unlock', 'embark on', 'transformative', 'follow for more']) assert.ok(r.warnings.some((w) => w.match.toLowerCase() === want), want);
  assert.ok(!lintCopy('REALMS 004 | GENESIS').warnings.some((w) => /realm/i.test(w.match)), 'REALMS is a series name, not slop');
  assert.ok(!lintCopy('#NDCH #Stoicism #Courage #Action #Philosophy #Motivation').warnings.length, 'hashtags are welcome');
});

test('fixCopy: drops the dash divider line, turns other dashes into commas, deletes invisibles', () => {
  assert.equal(fixCopy('The map draws itself.\n\n—\nSOUNDING · 036 · NDCH Dreamforge'), 'The map draws itself.\n\nSOUNDING · 036 · NDCH Dreamforge');
  assert.equal(fixCopy('Wait — then move.'), 'Wait, then move.');
  assert.equal(fixCopy('Hold on – it gets worse.'), 'Hold on, it gets worse.');
  assert.equal(fixCopy('Qu​iet 💪🏾'), 'Quiet 💪🏾');
  assert.deepEqual(rules(fixCopy('a — b\n—\nc​')), []);
});

test('draft kits are blocked by copy errors; live kits are not', () => {
  const p = structuredClone(loadPosts().find((x) => x.status === 'draft')!) as ReelPost;
  assert.deepEqual(copyLintErrors(p, 'x'), [], 'drafts in the hub pass');
  p.platforms.instagram.caption += '\n\nDo the work — every day.';
  const errs = validatePost(p);
  assert.ok(errs.some((e) => e.includes('em dash')) && errs.some((e) => e.includes('"the work"')), errs.join('\n'));
  p.status = 'posted';
  assert.ok(!validatePost(p).some((e) => e.includes('em dash')), 'posted copy is out already; reported by copy:lint --all, not blocked');
});

test('every draft kit in the hub passes the hard rules', () => {
  for (const dir of [undefined, FREQ_DIR, REALMS_DIR, ARTIFACTS_DIR])
    for (const p of loadPosts(dir).filter((x) => x.status === 'draft'))
      assert.deepEqual(copyLintErrors(p, `${p.posting}_${p.title}`), []);
});

test('release gate: caption-copy check on the burned-in captions', () => {
  assert.ok(CHECKS.includes('caption-copy'));
  assert.equal(captionCopyCheck([{ start: 0, end: 1, text: 'Clarity comes second.' }]).ok, true);
  const bad = captionCopyCheck([{ start: 0, end: 1, text: 'Clarity — second.' }, { start: 1, end: 2, text: 'Cut the noise.' }]);
  assert.equal(bad.ok, false);
  assert.equal(bad.problems.length, 2);
});
