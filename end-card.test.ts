import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { fillEndCardTemplate, lineFromQuote, resolveEndCard } from './lib/end-card.ts';

test('line comes from the last sentence of the quote when it is short', () => {
  assert.equal(lineFromQuote('You are not the metal. You are the hand.'), 'YOU ARE THE HAND');
  assert.equal(lineFromQuote('The door was never locked, you just never pushed it hard enough.'), '');
  assert.equal(lineFromQuote(undefined), '');
});

test('resolveEndCard reads the seed, honours false and overrides', () => {
  const seed = { episode_name: 'Same Iron', posting_number: '031', quote: 'You are not the metal. You are the hand.' };
  assert.deepEqual(resolveEndCard(seed), { number: '031', title: 'SAME IRON', line: 'YOU ARE THE HAND' });
  assert.equal(resolveEndCard({ ...seed, end_card: false }), null);
  assert.equal(resolveEndCard({ quote: 'x' }), null);
  assert.equal(resolveEndCard({ ...seed, end_card: { line: 'Cast the key' } })?.line, 'CAST THE KEY');
  assert.throws(() => resolveEndCard({ ...seed, end_card: { colour: 'red' } }), /unknown key/);
  assert.throws(() => resolveEndCard({ ...seed, end_card: { line: '<b>x</b>' } }), /must not contain/);
});

test('the template fills every placeholder and times the card to the reel', () => {
  const html = readFileSync('hyperframes/end-card-template/index.html', 'utf8');
  const out = fillEndCardTemplate(html, { number: '031', title: 'SAME IRON', line: 'YOU ARE THE HAND' }, 48.5);
  assert.doesNotMatch(out, /\{\{/);
  assert.match(out, /data-duration="50.5"/);
  assert.match(out, /SAME IRON/);
  const noLine = fillEndCardTemplate(html, { number: '031', title: 'X', line: '' }, 40);
  assert.match(noLine, /#line \{ display: none/);
});
