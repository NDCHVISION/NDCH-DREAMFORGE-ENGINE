import test from 'node:test';
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { copyFileSync, mkdtempSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

import { MASTER_AAC_BITRATE, MASTER_TRUE_PEAK_MAX_DB, masterLoudnessInPlace, nextLimitDb } from './lib/audio/render-final-mix.ts';

const hasFfmpeg = spawnSync('ffmpeg', ['-version']).status === 0;

test('final mix mastering reaches the target loudness with the encoded true peak at or under -1 dBTP', { skip: !hasFfmpeg }, () => {
  const dir = mkdtempSync(join(tmpdir(), 'master-'));
  const v = join(dir, 'v.mp4');
  // Quiet speech-like signal with loud spikes: a linear loudnorm cannot raise it to -14.
  const r = spawnSync('ffmpeg', [
    '-v', 'error', '-y', '-f', 'lavfi', '-i', 'color=black:s=64x64:d=6',
    '-f', 'lavfi', '-i', "aevalsrc='0.05*sin(2*PI*220*t)*(0.6+0.4*sin(2*PI*3*t))+0.9*sin(2*PI*80*t)*lt(mod(t\\,1.5)\\,0.03)':s=48000:d=6",
    '-shortest', '-c:v', 'libx264', '-c:a', 'aac', v,
  ]);
  assert.equal(r.status, 0, String(r.stderr));
  masterLoudnessInPlace(v, -14);
  const m = spawnSync('ffmpeg', ['-hide_banner', '-i', v, '-af', 'ebur128=peak=true', '-f', 'null', '-'], { encoding: 'utf8' });
  const i = Number([...m.stderr.matchAll(/I:\s+(-?[\d.]+) LUFS/g)].pop()![1]);
  const p = Number([...m.stderr.matchAll(/Peak:\s+(-?[\d.]+) dBFS/g)].pop()![1]);
  assert.ok(Math.abs(i + 14) <= 0.6, `integrated ${i} LUFS`);
  assert.ok(p <= -1.0, `true peak ${p} dBTP (031 SAME IRON shipped at -0.6)`);
});

test('mastering lowers the limiter by the AAC overshoot until the true peak holds', () => {
  assert.equal(MASTER_TRUE_PEAK_MAX_DB, -1);
  assert.equal(nextLimitDb(-1.8, -1.3), -1.8);
  assert.equal(nextLimitDb(-1.8, -1.0), -1.8);
  // 031 SAME IRON's numbers: -1.2 limit came out at -0.6 dBTP -> next limit -1.8 (0.4 over, 0.2 margin)
  assert.equal(nextLimitDb(-1.2, -0.6), -1.8);
});

test('mastering settles on a real dynamic bed with hard hits (038 FREE FALL failed at 192k)', { skip: !hasFfmpeg }, () => {
  assert.equal(MASTER_AAC_BITRATE, '256k');
  // 25 s of the 038 FREE FALL voice + music mix (The Weight of Silence), one-pass loudnorm as in
  // the workflow. At 192k the encoded true peak swung from +0.7 to -2.5 dBTP between passes, the
  // limiter kept ratcheting down and mastering stopped at -14.5 LUFS / -3.5 dBTP.
  const dir = mkdtempSync(join(tmpdir(), 'master-hits-'));
  const v = join(dir, 'v.mp4');
  copyFileSync('fixtures/038_free_fall_mix_excerpt.mp4', v);
  masterLoudnessInPlace(v, -14);
  const m = spawnSync('ffmpeg', ['-hide_banner', '-i', v, '-af', 'ebur128=peak=true', '-f', 'null', '-'], { encoding: 'utf8' });
  const i = Number([...m.stderr.matchAll(/I:\s+(-?[\d.]+) LUFS/g)].pop()![1]);
  const p = Number([...m.stderr.matchAll(/Peak:\s+(-?[\d.]+) dBFS/g)].pop()![1]);
  assert.ok(Math.abs(i + 14) <= 0.3, `integrated ${i} LUFS`);
  assert.ok(p <= -1.0, `true peak ${p} dBTP`);
});
