import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import {
  HOLD_MAX_SECS, HOOK_TEXT_MAX_START_SECS, RELEASE_GATE_FROM, STALL_MIN_SECS, STALL_MOTION_MAX, VOICE_GAP_MAX_SECS,
  captionSyncCheck, compositions, cueStartProblems, corr, gateApplies, holdCheck, hookTextCheck, parseSrt, resolveWaivers, stallCheck, verdict, verifyReport, voiceGapCheck,
} from './lib/release-gate.ts';

const SRT = `1
00:00:00,000 --> 00:00:01,800
The same iron

2
00:00:01,900 --> 00:00:03,500
breaks some men

3
00:00:05,600 --> 00:00:07,000
and makes others
`;

test('gate: limits are locked (loosening one is a deliberate edit to this test)', () => {
  assert.equal(RELEASE_GATE_FROM, 42);
  assert.equal(HOOK_TEXT_MAX_START_SECS, 0.1);
  assert.equal(VOICE_GAP_MAX_SECS, 1.5);
  assert.equal(HOLD_MAX_SECS, 4.0);
  assert.equal(STALL_MOTION_MAX, 1.0);
  assert.equal(STALL_MIN_SECS, 2);
});

test('srt: parses cues in order with comma or dot milliseconds', () => {
  const c = parseSrt(SRT.replace('00:00:05,600', '00:00:05.600'));
  assert.equal(c.length, 3);
  assert.deepEqual(c.map((x) => x.start), [0, 1.9, 5.6]);
  assert.equal(c[2].text, 'and makes others');
});

test('hook-text: the first line must be on screen from frame one', () => {
  assert.equal(hookTextCheck(parseSrt(SRT)).ok, true);
  const late = hookTextCheck([{ start: 1.0, end: 2, text: 'Never negative.' }]);
  assert.equal(late.ok, false);
  assert.match(late.problems[0], /1\.00 s/);
  assert.equal(hookTextCheck([]).ok, false, 'no captions fails');
});

test('voice-gap: dead air over 1.5 s between lines fails', () => {
  const r = voiceGapCheck(parseSrt(SRT));
  assert.equal(r.ok, false);
  assert.match(r.problems[0], /2\.10 s of dead air from 3\.50 s to 5\.60 s/);
  assert.equal(voiceGapCheck([{ start: 0, end: 1, text: 'a' }, { start: 2.5, end: 3, text: 'b' }]).ok, true, 'exactly 1.5 s passes');
});

test('hold: a composition held past 4 s before the last line fails; the end title after it may hold', () => {
  assert.equal(holdCheck([[0, 3], [3, 6.9], [6.9, 20]], 7).ok, true, 'the long last stretch starts at the last line');
  const r = holdCheck([[0, 3], [3, 9.5], [9.5, 12]], 12);
  assert.equal(r.ok, false);
  assert.match(r.problems[0], /6\.50 s from 3\.00 s to 9\.50 s/);
});

test('compositions: a frame that stops resembling the shot\'s first frame starts a new one', () => {
  const a = [0, 10, 20, 30, 40, 50], b = [50, 40, 30, 20, 10, 0];
  assert.ok(corr(a, a) > 0.99 && corr(a, b) < -0.99);
  const segs = compositions([a, a, a, b, b], 1);
  assert.deepEqual(segs, [[0, 3], [3, 5]]);
});

test('stall: 2+ seconds of near-still picture before the last line fails', () => {
  assert.equal(stallCheck([4, 3, 0.5, 4, 0.8, 5], 6).ok, true, 'single quiet seconds pass');
  const r = stallCheck([4, 0.6, 0.4, 0.9, 5], 5);
  assert.equal(r.ok, false);
  assert.match(r.problems[0], /from 1 s to 4 s/);
  assert.equal(stallCheck([4, 5, 0.2, 0.1, 0.1], 2).ok, true, 'stillness after the last line is the end title');
});

test('waivers: need a known check and a real reason', () => {
  assert.deepEqual(resolveWaivers(undefined), {});
  assert.deepEqual(resolveWaivers({ hold: 'Single unbroken take is the whole point of this reel.' }), { hold: 'Single unbroken take is the whole point of this reel.' });
  assert.throws(() => resolveWaivers({ hold: 'because' }));
  assert.throws(() => resolveWaivers({ vibes: 'A long enough reason that is not a check.' }));
  assert.throws(() => resolveWaivers(['hold']));
});

test('verdict: blocks from reel 042, waivers count, earlier reels only report', () => {
  const fail = [{ check: 'hold' as const, ok: false, detail: '', problems: ['x'] }];
  assert.equal(gateApplies('NDCH_041_BACKWASH'), false);
  assert.equal(gateApplies('NDCH_042_NEXT'), true);
  assert.equal(verdict(fail, {}, true).status, 'fail');
  assert.equal(verdict(fail, {}, false).status, 'report-only');
  assert.equal(verdict(fail, { hold: 'Single unbroken take is the point.' }, true).status, 'pass');
});

test('wiring: the Express workflow runs the gate before the upload, strict, with the seed waiver', () => {
  const wf = readFileSync('.github/workflows/express-reel.yml', 'utf8');
  const gate = wf.indexOf('name: Release gate (rule 37)');
  const upload = wf.indexOf('name: Upload final video + caption');
  assert.ok(gate > 0 && gate < upload, 'gate step comes before the upload');
  assert.match(wf.slice(gate, upload), /release-gate\.ts .*--spec "\$SPEC".*--strict/);
  assert.match(wf.slice(gate, upload), /exit "\$RC"/);
  assert.match(readFileSync('scripts/express-build.ts', 'utf8'), /spec\.release_gate_waiver = gateWaivers/);
  assert.match(readFileSync('DIRECTION.md', 'utf8'), /## Rule 37/);
});

test('caption-sync flags a word held back behind a pause inside one cue (037 MAYBE render 10)', () => {
  const words = [
    { word: 'The', startSeconds: 5.28, endSeconds: 5.4 },
    { word: 'farmer', startSeconds: 5.4, endSeconds: 5.7 },
    { word: 'said:', startSeconds: 5.7, endSeconds: 5.96 },
    { word: 'maybe.', startSeconds: 7.06, endSeconds: 7.8 },
  ];
  const bad = captionSyncCheck([{ start: 5.28, end: 7.8, text: 'The farmer said: maybe.' }], words);
  assert.equal(bad.ok, false);
  assert.match(bad.problems[0], /maybe/);
  const good = captionSyncCheck([
    { start: 5.28, end: 7.06, text: 'The farmer said:' },
    { start: 7.06, end: 7.8, text: 'maybe.' },
  ], words);
  assert.equal(good.ok, true);
  assert.equal(captionSyncCheck([], undefined).ok, true);
});

test('caption-sync flags a cue that starts late or early against its first spoken word (031 SAME IRON, Astra trial)', () => {
  // Real timings from the posted 031 SAME IRON (engine 037): the captions trail the voice.
  const words = [
    { word: 'You', startSeconds: 36.36, endSeconds: 36.5 }, { word: 'are', startSeconds: 36.5, endSeconds: 36.62 },
    { word: 'not', startSeconds: 36.62, endSeconds: 36.8 }, { word: 'the', startSeconds: 36.8, endSeconds: 36.9 },
    { word: 'metal.', startSeconds: 36.9, endSeconds: 37.5 },
    { word: 'You', startSeconds: 37.78, endSeconds: 37.9 }, { word: 'are', startSeconds: 37.9, endSeconds: 38.0 },
    { word: 'the', startSeconds: 38.0, endSeconds: 38.1 }, { word: 'hand.', startSeconds: 38.1, endSeconds: 38.6 },
  ];
  const late = [
    { start: 37.56, end: 38.82, text: 'You are not the metal.' },
    { start: 39.21, end: 40.41, text: 'You are the hand.' },
  ];
  const problems = cueStartProblems(late, words);
  assert.equal(problems.length, 2);
  assert.match(problems[1], /You are the hand.*1\.43 s late|You are the hand.*late/);
  assert.equal(captionSyncCheck(late, words).ok, false);
  const onTime = [
    { start: 36.36, end: 37.6, text: 'You are not the metal.' },
    { start: 37.8, end: 38.9, text: 'You are the hand.' },
  ];
  assert.deepEqual(cueStartProblems(onTime, words), []);
  assert.equal(captionSyncCheck(onTime, words).ok, true);
  // A single word put up a second before it is spoken (037 MAYBE, cue 'maybe.') is early.
  const early = cueStartProblems([{ start: 6.78, end: 8.42, text: 'maybe.' }], [{ word: 'maybe.', startSeconds: 7.75, endSeconds: 8.3 }]);
  assert.match(early[0], /early/);
});

test('a gate pass belongs to one exact file', () => {
  assert.deepEqual(verifyReport({ status: 'pass', sha256: 'a' }, 'a'), []);
  assert.match(verifyReport({ status: 'pass', sha256: 'a' }, 'b').join(), /not the one/);
  assert.match(verifyReport({ status: 'pass' }, 'a').join(), /no sha256/);
  assert.deepEqual(verifyReport({ status: 'report-only', sha256: 'a', results: [{ ok: true }] }, 'a'), []);
  assert.match(verifyReport({ status: 'report-only', sha256: 'a', results: [{ ok: false }] }, 'a').join(), /not pass/);
  assert.match(verifyReport({ status: 'fail', sha256: 'a' }, 'a').join(), /not pass/);
});
