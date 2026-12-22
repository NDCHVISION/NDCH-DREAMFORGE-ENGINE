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

test('the held frame settles back to 100% by the end, so the loop seam sees the true last frame', () => {
  const html = readFileSync('hyperframes/end-card-template/index.html', 'utf8');
  const out = fillEndCardTemplate(html, { number: '037', title: 'MAYBE', line: "DON'T NAME IT YET" }, 43.6);
  assert.match(out, /scale: 1\.03, duration: 1\.3, ease: "none" \}, 43\.6\)/);
  assert.match(out, /tl\.to\("#hold", \{ scale: 1\.0, duration: 0\.65, ease: "power1\.inOut" \}, 44\.9\)/);
});

test('hold_clip plays a moving clip through the hold, with no push of its own', () => {
  const seed = { episode_name: 'Maybe', posting_number: '037', end_card: { line: 'x', hold_clip: 'reels/express/presets/X/endhold.mp4' } };
  const card = resolveEndCard(seed)!;
  assert.equal(card.holdClip, 'reels/express/presets/X/endhold.mp4');
  const out = fillEndCardTemplate(readFileSync('hyperframes/end-card-template/index.html', 'utf8'), card, 45);
  assert.match(out, /<video id="hold"[^>]*assets\/hold\.mp4[^>]*data-start="45"[^>]*data-duration="2"/);
  assert.doesNotMatch(out, /last_frame\.png/);
  assert.match(out, /scale: 1\.0, duration: 1\.3/);
  assert.throws(() => resolveEndCard({ ...seed, end_card: { hold_clip: '../x.mp4' } }), /inside the repo/);
  assert.throws(() => resolveEndCard({ ...seed, end_card: { hold_clip: 'x.png' } }), /inside the repo/);
});
