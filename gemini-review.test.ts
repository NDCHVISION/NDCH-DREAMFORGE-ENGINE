import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import {
  DEFAULT_PASS_BAR, MAX_ROUNDS, RESPONSE_SCHEMA, buildPrompt, costUsd, parseReview, renderMarkdown, roundAllowed, rubricFor,
  samplingFps, slug, toSeconds, verdict, type Review,
} from './lib/gemini-review.ts';

const clean: Review = {
  score: 9.4, summary: 'Strong.', hook: { verdict: 'stops the scroll', note: 'Pour hits at 0:00.3.' },
  findings: [{ start: '0:31.0', end: '0:31.5', area: 'audio', severity: 'minor', issue: 'Hit lands 2 frames late.', fix: 'Shift the hit -0.08 s.' }],
  strengths: ['Hook'], previous: [], path_to_nine: { steps: [], reachable: true, ceiling: '' },
};
const techOk = [{ name: 'loudness', ok: true, detail: '-14.0 LUFS' }];

test('gate: the round cap is 3 and is not loosened', () => {
  assert.equal(MAX_ROUNDS, 3);
  assert.ok(DEFAULT_PASS_BAR >= 9);
  assert.equal(roundAllowed(3, false), true);
  assert.equal(roundAllowed(4, false), false);
  assert.equal(roundAllowed(4, true), true);
  assert.equal(roundAllowed(0, true), false);
});

test('verdict: PASS needs the bar, a hook that stops the scroll, no blocker/major, and every machine check', () => {
  assert.equal(verdict(clean, techOk, 1), 'PASS');
  assert.equal(verdict({ ...clean, score: 8.9 }, techOk, 1), 'NEEDS WORK');
  assert.equal(verdict({ ...clean, hook: { verdict: 'weak', note: '' } }, techOk, 1), 'NEEDS WORK');
  assert.equal(verdict({ ...clean, findings: [{ ...clean.findings[0], severity: 'major' }] }, techOk, 1), 'NEEDS WORK');
  assert.equal(verdict(clean, [{ name: 'true peak', ok: false, detail: '-0.2 dBTP' }], 1), 'NEEDS WORK');
  assert.equal(verdict({ ...clean, score: 7 }, techOk, 3), 'STOP: round cap');
});

test('parse: fenced JSON is read, junk enums are coerced, findings sort blocker first then by time', () => {
  const r = parseReview('```json\n' + JSON.stringify({
    score: 12, summary: ' ok ', hook: { verdict: 'amazing', note: 'x' },
    findings: [
      { start: '0:20.0', end: '0:21', area: 'captions', severity: 'minor', issue: 'a', fix: 'b' },
      { start: '0:05.0', end: '0:06', area: 'nonsense', severity: 'huge', issue: 'c', fix: 'd' },
      { start: '0:30.0', end: '0:31', area: 'artifacts', severity: 'blocker', issue: 'e', fix: 'f' },
      { start: '0:01.0', area: 'hook', severity: 'major', issue: '', fix: 'dropped: no issue' },
    ],
    strengths: [], previous: [{ issue: 'old', resolved: true, note: '' }],
  }) + '\n```');
  assert.equal(r.score, 10);
  assert.equal(r.hook.verdict, 'weak');
  assert.deepEqual(r.findings.map((f) => [f.severity, f.area]), [['blocker', 'artifacts'], ['major', 'story'], ['minor', 'captions']]);
  assert.equal(r.previous[0].resolved, true);
});

test('parse: a reply that is not a review throws instead of passing', () => {
  assert.throws(() => parseReview('Sorry, I cannot watch videos.'));
  assert.throws(() => parseReview(JSON.stringify({ summary: 'no score', findings: [] })));
  assert.throws(() => parseReview(JSON.stringify({ score: 9, summary: 'no findings' })));
});

test('prompt: carries the house rules, the machine numbers and last round\'s findings', () => {
  const p = buildPrompt({ kind: 'reel', title: '031 SAME IRON', round: 2, previous: clean.findings, tech: techOk, durationS: 50.4 });
  for (const s of ['frame one', 'Peak, mellow, peak', 'dancing', 'em dash', 'last frame flows into the first', '-14.0 LUFS', 'round 2', 'Hit lands 2 frames late']) assert.ok(p.includes(s), s);
  assert.ok(!p.includes('—'), 'no em dash in the prompt');
  assert.ok(!rubricFor('long').some((r) => r.area === 'loop'), 'long-form is not judged on looping');
});

test('cost, sampling and helpers', () => {
  assert.equal(costUsd({ promptTokenCount: 1_000_000, candidatesTokenCount: 50_000, thoughtsTokenCount: 50_000 }), 4.5);
  assert.equal(samplingFps('reel', 50), 4);
  assert.equal(samplingFps('realms', 200), 2);
  assert.equal(samplingFps('long', 30), 1);
  assert.equal(toSeconds('1:05.5'), 65.5);
  assert.equal(toSeconds('bad'), 0);
  assert.equal(slug('031 | SAME IRON'), '031_SAME_IRON');
});

test('report: verdict, findings with fixes, and a triage table for the next round', () => {
  const md = renderMarkdown({ title: '031 SAME IRON', file: 'x.mp4', sha256: 'a'.repeat(64), model: 'gemini-4-neon', round: 1, review: clean, tech: techOk, verdict: 'PASS', usd: 0.21, passBar: 9 });
  for (const s of ['**PASS**', 'round 1 of 3', 'Fix: Shift the hit', '| Finding | Fixed / rejected | Why |']) assert.ok(md.includes(s), s);
});

test('wiring: the workflow keeps the key in secrets and inputs out of run:', () => {
  const wf = readFileSync('.github/workflows/gemini-review.yml', 'utf8');
  assert.ok(wf.includes('secrets.GEMINI_API_KEY'));
  assert.ok(/permissions:\s*\n\s*contents: read/.test(wf));
  const runBlocks = wf.split('\n').filter((l) => /^\s+run: /.test(l) || /^\s{10,}\S/.test(l));
  assert.ok(!runBlocks.some((l) => l.includes('${{ inputs.') || l.includes('${{ github.event.')), 'inputs reach shell through env only');
});

test('rule 45: every score under 9 asks for, and reports, the way to a 9', () => {
  const p = buildPrompt({ kind: 'realms', title: 'REALMS 002 II', round: 1, tech: techOk, durationS: 324 });
  assert.ok(p.includes('what exactly would bring this to a 9'));
  assert.ok((RESPONSE_SCHEMA.required as readonly string[]).includes('path_to_nine'));
  const low = parseReview(JSON.stringify({
    score: 6.4, summary: '', findings: [], path_to_nine: { reachable: false, ceiling: 'Needs a rebuild.', steps: [
      { change: 'trim', gain: 0.2, effort: 'edit or grade' }, { change: 'beams', gain: 0.5, effort: 're-render one shot' }, { change: '', gain: 3, effort: 'x' },
    ] },
  }));
  const md = (review: Review) => renderMarkdown({ title: 'T', file: 'f', sha256: 'a'.repeat(64), model: 'm', round: 1, review, tech: techOk, verdict: 'NEEDS WORK', usd: 0, passBar: DEFAULT_PASS_BAR });
  assert.match(md(low), /What would bring it to a 9\n1\. beams \(\+0\.5, to 6\.9\).*\n2\. trim \(\+0\.2, to 7\.1\)/);
  assert.match(md(low), /without a rebuild: \*\*no\*\*\. Needs a rebuild/);
  assert.match(md(parseReview(JSON.stringify({ score: 8, summary: '', findings: [] }))), /MISSING/);
  assert.ok(!md(clean).includes('What would bring it'));
});
