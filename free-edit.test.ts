import test from 'node:test';
import assert from 'node:assert/strict';
import { execFileSync, spawnSync } from 'node:child_process';
import { mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import {
  FPS, MIN_SHOT_SECS, clipEdges, cuesFromWords, editProblems, frameFilter, isRetake, lineStarts, placeInClip, planMontage, planTalking,
  retimeWords, shotLengths, toSrt, type EditList, type RawClip, type Word,
} from './lib/free-edit.ts';
import { HOLD_MAX_SECS, captionSyncCheck, hookTextCheck } from './lib/release-gate.ts';

const hasFfmpeg = !spawnSync('ffmpeg', ['-version']).error;
/** "word word|gap|word": 0.3 s a word, 0.05 s between words, or the gap given. */
function talk(script: string, at = 0.5): Word[] {
  const out: Word[] = [];
  let t = at;
  for (const part of script.split('|')) {
    if (/^\d/.test(part)) { t += Number(part); continue; }
    for (const word of part.trim().split(/\s+/)) { out.push({ word, startSeconds: +t.toFixed(3), endSeconds: +(t + 0.3).toFixed(3) }); t += 0.35; }
  }
  return out;
}
const sum = (xs: number[]) => xs.reduce((a, b) => a + b, 0);

test('talking: dead air, fillers and a repeated line come out, and are listed', () => {
  const words = talk('Carry the weight.|2|Um|0.4|Carry the weight.|1.5|It makes you stronger.');
  const { segments, dropped } = planTalking('a.mp4', words, 12);
  assert.deepEqual(segments.map((s) => s.text), ['Carry the weight.', 'It makes you stronger.']);
  assert.deepEqual(dropped.map((d) => d.reason).sort(), ['filler', 'said again right after']);
  assert.ok(segments[0].in > words[3].endSeconds - 0.02, 'the later take is the one kept');
  assert.notEqual(segments[0].zoom, segments[1].zoom);
});

test('talking: a filler inside a line splits the line around it', () => {
  const words = talk('You carry uh the weight.');
  const { segments } = planTalking('a.mp4', words, 5);
  assert.equal(segments.length, 2);
  assert.ok(segments[0].out <= words[2].startSeconds + 1 / FPS && segments[1].in >= words[2].endSeconds - 1 / FPS);
});

test('talking: lines that only open the same way are kept', () => {
  const l = talk("You don't need luck. You don't need permission.");
  assert.equal(isRetake(l.slice(0, 4), l.slice(4)), false);
  assert.equal(planTalking('a.mp4', l, 6).dropped.length, 0);
});

test('talking: a long stretch changes size without losing or repeating a moment', () => {
  const words = talk('One two three four five six seven, eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen.');
  const { segments } = planTalking('a.mp4', words, 9);
  assert.ok(segments.length >= 2 && segments.every((s) => s.out - s.in <= HOLD_MAX_SECS));
  for (let i = 1; i < segments.length; i++) { assert.equal(segments[i].in, segments[i - 1].out); assert.notEqual(segments[i].zoom, segments[i - 1].zoom); }
  assert.equal(segments.map((s) => s.text).join(' ').split(' ').length, 18);
});

test('talking: silence is an error with the way out', () => {
  assert.throws(() => planTalking('a.mp4', [], 5), /--kind montage/);
});

test('retime: words land on the finished timeline', () => {
  const words = talk('One.|2|Two.');
  const { segments } = planTalking('a.mp4', words, 5);
  const w = retimeWords(segments, { 'a.mp4': words });
  assert.equal(w.length, 2);
  const first = segments[0].out - segments[0].in;
  assert.ok(w[1].startSeconds >= first && w[1].startSeconds < first + 0.15);
});

test('montage: shots fill the time, stay under the hold limit and prefer line starts', () => {
  for (const total of [5, 17.3, 42.77, 60]) {
    const l = shotLengths(total, 3.2, []);
    assert.ok(Math.abs(sum(l) - total) < 1 / FPS);
    assert.ok(l.every((x) => x <= HOLD_MAX_SECS + 1 / FPS && x >= MIN_SHOT_SECS - 1 / FPS), `${total}: ${l}`);
  }
  assert.ok(Math.abs(shotLengths(12, 3, [2.6])[0] - 2.6) < 1 / FPS);
});

const clip = (src: string, secs: number, motion = [3]): RawClip => ({ src, secs, motion });
test('montage: never asks a clip for footage it does not have, even when it is tight', () => {
  const clips = [clip('1', 5), clip('2', 10), clip('3', 10), clip('4', 11.8), clip('5', 7.9)];
  const segs = planMontage(42.8, 3.2, [], clips);
  assert.ok(Math.abs(sum(segs.map((s) => s.out - s.in)) - 42.8) < 0.05);
  for (const s of segs) assert.ok(s.out <= clips.find((c) => c.src === s.src)!.secs + 0.05);
  assert.deepEqual([...new Set(segs.map((s) => s.src))], ['1', '2', '3', '4', '5']);
  for (let i = 1; i < segs.length; i++) if (segs[i].src === segs[i - 1].src) assert.ok(segs[i].in >= segs[i - 1].out - 0.05 && segs[i].zoom !== segs[i - 1].zoom);
  assert.throws(() => clipEdges(50, clips, []), /add 5\.3 s of footage/);
});

test('montage: a shot goes to the liveliest stretch, and quiet ones get a push', () => {
  assert.deepEqual(placeInClip([2], clip('a', 8, [1, 1, 1, 1, 9, 9, 1, 1])), [4]);
  assert.ok(planMontage(3, 3, [], [clip('a', 4, [0.4])])[0].push! > 1);
  assert.equal(planMontage(3, 3, [], [clip('a', 4, [5])])[0].push, undefined);
});

test('montage: cuts are offered at new lines', () => {
  assert.equal(lineStarts(talk('Bad luck. Good luck.')).length, 1);
});

test('captions: five words at most, first on frame one, none held across a pause', () => {
  const words = talk('Months later the horse came back leading a stallion.|0.7|Maybe.', 0.2);
  const cues = cuesFromWords(words, 6);
  assert.ok(cues.every((c) => c.text.split(/\s+/).length <= 5));
  const g = cues.map((c) => ({ start: c.startSeconds, end: c.endSeconds, text: c.text }));
  assert.ok(hookTextCheck(g).ok && captionSyncCheck(g, words).ok);
  assert.match(toSrt(cues), /^1\n00:00:00,000 --> /);
});

test('edit list: mistakes are named before anything renders', () => {
  const e: EditList = { id: 'x y', kind: 'talking', fps: 30, segments: [{ src: 'a', in: 2, out: 9 }, { src: 'b', in: 0, out: 1 }], dropped: [], clip_transitions: [{ after_clip: 1, type: 'dissolve', note: 'n' }], captions: { enabled: false, words: [], text: '#FFFFFF', highlight: '#E9C46A', highlight_words: [] } };
  const p = editProblems(e, { a: 5 }).join('\n');
  for (const re of [/id may only/, /segment 1: ends at 9/, /segment 2: b not found/, /cuts only/]) assert.match(p, re);
});

test('frame: a push is drawn at double size and lands on 1080x1920', () => {
  assert.match(frameFilter({ src: 'a', in: 0, out: 2, push: 1.1 }, 30, 60), /crop=2160:3840.*zoompan=.*on\/59.*s=1080x1920/);
  assert.doesNotMatch(frameFilter({ src: 'a', in: 0, out: 2 }, 30, 60), /zoompan/);
});

test('render: sound and picture stay together across cuts, from a landscape clip', { skip: !hasFfmpeg }, () => {
  const dir = mkdtempSync(join(tmpdir(), 'edit-')), src = join(dir, 'raw.mp4'), id = `test_sync_${process.pid}`;
  // Every second: a white flash and a beep together, 0.1 s long. 25 fps, so the rate change is tested too.
  execFileSync('ffmpeg', ['-v', 'error', '-y', '-f', 'lavfi', '-i', "color=black:s=640x360:r=25:d=10,drawbox=c=white:t=fill:enable='lt(mod(t,1),0.1)'", '-f', 'lavfi', '-i', "aevalsrc='0.8*sin(2*PI*880*t)*lt(mod(t,1),0.1)':s=48000:d=10", '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-c:a', 'aac', src]);
  const segments = [[0.5, 1.7], [2.633, 4.2], [5.4, 6.5], [7.8, 9.3]].map(([a, b], i) => ({ src, in: a, out: b, zoom: i % 2 ? 1.12 : 1 }));
  const list: EditList = { id, kind: 'talking', fps: 30, segments, dropped: [], captions: { enabled: false, words: [], text: '#F5F2EB', highlight: '#E9C46A', highlight_words: [] } };
  const file = join(dir, 'edit.json');
  writeFileSync(file, JSON.stringify(list));
  try {
    const r = spawnSync('npx', ['tsx', 'scripts/free-edit.ts', 'render', file, '--draft', '--profile', 'none'], { encoding: 'utf8' });
    const out = join('renders', 'edits', id, `${id}_DRAFT.mp4`);
    assert.match(r.stdout, /DRAFT\.mp4/, r.stderr);
    const px = execFileSync('ffmpeg', ['-v', 'error', '-i', out, '-vf', 'scale=1:1:flags=area,format=gray', '-f', 'rawvideo', '-'], { maxBuffer: 1 << 26 });
    const pcm = execFileSync('ffmpeg', ['-v', 'error', '-i', out, '-ac', '1', '-ar', '8000', '-f', 's16le', '-'], { maxBuffer: 1 << 26 });
    const flashes: number[] = [], beeps: number[] = [];
    for (let i = 1; i < px.length; i++) if (px[i] > 120 && px[i - 1] <= 120) flashes.push(i / 30);
    let quiet = 9999;
    for (let i = 0; i < pcm.length / 2; i++) { if (Math.abs(pcm.readInt16LE(i * 2)) > 4000) { if (quiet > 800) beeps.push(i / 8000); quiet = 0; } else quiet++; }
    // Kept: the marks at 1, 3, 4, 6, 8 and 9 s.
    assert.equal(flashes.length, 6);
    assert.equal(beeps.length, 6);
    flashes.forEach((f, i) => assert.ok(Math.abs(f - beeps[i]) <= 0.05, `flash ${f} against beep ${beeps[i]}`));
  } finally { rmSync(dir, { recursive: true, force: true }); rmSync(join('renders', 'edits', id), { recursive: true, force: true }); }
});
