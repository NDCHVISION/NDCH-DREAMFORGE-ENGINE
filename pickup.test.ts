import test from 'node:test';
import assert from 'node:assert/strict';
import { execFileSync, spawnSync } from 'node:child_process';
import { mkdtempSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

import {
  PICKUP_MAX_GAP_SECS,
  audioPackets,
  pickupCheckProblems,
  pickupLengthProblems,
  pickupRoutes,
  pickupSpliceArgs,
  pickupSpliceFilter,
  probeVideo,
  resolvePickupWindow,
} from './lib/pickup.ts';

const base = { fps: 30, durationSecs: 20 };
// CI runners have no ffmpeg; the rendered test runs wherever renders are made (as in loop-seam.test.ts).
const hasFfmpeg = !spawnSync('ffmpeg', ['-version']).error;

test('pickup: the window covers the beat plus a blend at each side', () => {
  const w = resolvePickupWindow({ ...base, inSecs: 3.2, outSecs: 4.6, blendFrames: 3 });
  assert.equal(w.blendSecs, 0.1);
  assert.equal(w.startSecs, 3.1);
  assert.equal(w.endSecs, 4.7);
  assert.equal(w.neededSecs, 1.6);
});

test('pickup: bad windows are refused with the reason', () => {
  assert.throws(() => resolvePickupWindow({ ...base, inSecs: 5, outSecs: 4 }), /out > in/);
  assert.throws(() => resolvePickupWindow({ ...base, inSecs: 1, outSecs: 1 + PICKUP_MAX_GAP_SECS + 0.5 }), /new shot, not a pickup/);
  assert.throws(() => resolvePickupWindow({ ...base, inSecs: 0.05, outSecs: 1, blendFrames: 4 }), /past the start/);
  assert.throws(() => resolvePickupWindow({ ...base, inSecs: 18, outSecs: 19.95 }), /past the end/);
  assert.throws(() => resolvePickupWindow({ ...base, inSecs: 2, outSecs: 3, blendFrames: 1.5 }), /whole number/);
});

test('pickup: routes run cheapest first and only paid ones carry credits', () => {
  const r = pickupRoutes(resolvePickupWindow({ ...base, inSecs: 3, outSecs: 5 }));
  assert.deepEqual(r.map((x) => x.id), ['code', 'free-wan', 'runway-gen45', 'runway-keyframes']);
  assert.match(r[2].cost, /^36 credits \(3 s/);
  assert.equal(r[1].pinsLastFrame, false);
  assert.equal(r[3].pinsLastFrame, true);
  assert.ok(r[1].generateSecs <= 5);
});

test('pickup: the graph opens the cut twice (no split) and blends both joins', () => {
  const w = resolvePickupWindow({ ...base, inSecs: 3.2, outSecs: 4.6, blendFrames: 3 });
  const f = pickupSpliceFilter(w, { width: 1080, height: 1920 });
  assert.doesNotMatch(f, /split/);
  assert.match(f, /\[0:v\]trim=end=3\.2,/);
  assert.match(f, /\[2:v\]trim=start=4\.6,/);
  assert.match(f, /trim=duration=1\.6/);
  assert.match(f, /xfade=transition=fade:duration=0\.1:offset=3\.1\[hp\]/);
  assert.match(f, /xfade=transition=fade:duration=0\.1:offset=4\.6\[v\]$/);
  const hard = pickupSpliceFilter(resolvePickupWindow({ ...base, inSecs: 3, outSecs: 4, blendFrames: 0 }), { width: 1080, height: 1920 });
  assert.match(hard, /concat=n=3:v=1:a=0\[v\]$/);
});

test('pickup: the audio is copied, never re-encoded, and the picture meets the render spec', () => {
  const w = resolvePickupWindow({ ...base, inSecs: 3, outSecs: 4 });
  const a = pickupSpliceArgs('cut.mp4', 'p.mp4', 'o.mp4', w, { width: 1080, height: 1920 });
  assert.equal(a[a.indexOf('-c:a') + 1], 'copy');
  assert.equal(a[a.indexOf('-crf') + 1], '18');
  assert.equal(a[a.indexOf('-c:v') + 1], 'libx264');
});

test('pickup: stretching is capped and a short pickup is caught before the splice', () => {
  const w = resolvePickupWindow({ ...base, inSecs: 3, outSecs: 5 });
  assert.throws(() => pickupSpliceFilter(w, { width: 8, height: 8, speed: 1.6 }), /regenerate instead/);
  assert.deepEqual(pickupLengthProblems(w, 3), []);
  assert.match(pickupLengthProblems(w, 2)[0], /needs 2\.267 s/);
});

test('pickup: the check fails a drifted length, touched audio and a jumping join', () => {
  const ok = { cutSecs: 10, outSecs: 10.01, fps: 30, cutAudioPackets: 400, outAudioPackets: 400, startJoinSsim: 0.9, endJoinSsim: 0.85 };
  assert.deepEqual(pickupCheckProblems(ok), []);
  const bad = pickupCheckProblems({ ...ok, outSecs: 10.5, outAudioPackets: 390, endJoinSsim: 0.4 });
  assert.equal(bad.length, 3);
  assert.match(bad[2], /end join/);
});

test('pickup: a real splice keeps length and audio, and the pickup fills the beat', { skip: !hasFfmpeg }, () => {
  const dir = mkdtempSync(join(tmpdir(), 'pickup-test-'));
  const cut = join(dir, 'cut.mp4');
  const pick = join(dir, 'pick.mp4');
  const out = join(dir, 'out.mp4');
  // A 4 s grey cut with a tone, and a 2 s red pickup.
  execFileSync('ffmpeg', ['-v', 'error', '-y', '-f', 'lavfi', '-i', 'color=c=gray:s=180x320:r=30:d=4', '-f', 'lavfi', '-i', 'sine=f=220:d=4',
    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-shortest', cut]);
  execFileSync('ffmpeg', ['-v', 'error', '-y', '-f', 'lavfi', '-i', 'color=c=red:s=360x640:r=24:d=2', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', pick]);
  const info = probeVideo(cut);
  const w = resolvePickupWindow({ inSecs: 1.5, outSecs: 2.5, fps: info.fps, durationSecs: info.durationSecs, blendFrames: 3 });
  execFileSync('ffmpeg', pickupSpliceArgs(cut, pick, out, w, { width: info.width, height: info.height }));
  const res = probeVideo(out);
  assert.equal(res.width, 180);
  assert.equal(res.height, 320);
  assert.ok(Math.abs(res.durationSecs - info.durationSecs) < 0.07, `length ${res.durationSecs} vs ${info.durationSecs}`);
  assert.equal(audioPackets(out), audioPackets(cut));
  // Mid-beat is the pickup (red), outside the window is the cut (grey), read as one averaged pixel.
  const rgb = (t: number) => [...execFileSync('ffmpeg', ['-v', 'error', '-ss', String(t), '-i', out, '-frames:v', '1', '-vf', 'scale=1:1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'])];
  const [r, g] = rgb(2.0);
  assert.ok(r > 180 && g < 60, `mid-beat should be the red pickup, got ${rgb(2.0)}`);
  const [r0, g0] = rgb(0.5);
  assert.ok(Math.abs(r0 - g0) < 10, `before the window should be the grey cut, got ${rgb(0.5)}`);
  const [r3, g3] = rgb(3.5);
  assert.ok(Math.abs(r3 - g3) < 10, `after the window should be the grey cut, got ${rgb(3.5)}`);
});
