import { execFileSync, spawnSync } from 'node:child_process';
import { join } from 'node:path';
import { tmpdir } from 'node:os';
import { mkdtempSync, readdirSync, readFileSync, rmSync } from 'node:fs';
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { resolveBinaural } from './lib/binaural.ts';
import type { detectKey } from './lib/audio/key.ts';
import { captionWords, checkSafeZone, diffWords, words, mixBaseHz, checkVideo, expectedTones, checkCoverLook, coverLook, QC } from './lib/freq-qc.ts';

const ass = `[V4+ Styles]
Style: Aff,NDCH Freq Serif,112,&H00EEF2F6,&H000000FF,&H40000000,&H00000000,0,0,0,0,100,100,1,0,1,4,0,5,60,60,0,1
Style: Head,NDCH Freq Serif,44,&H006AC4E9,&H000000FF,&H60000000,&H00000000,0,0,0,0,100,100,22,0,1,1.5,0,8,60,60,190,1
[Events]
Dialogue: 0,0:00:00.00,0:03:32.40,Head,,0,0,0,,{\\blur1}NDCH FREQ 001
Dialogue: 1,0:00:00.17,0:00:02.65,Aff,,0,0,0,,{\\pos(540,1440)\\blur1.5}I love {\\1c&H6AC4E9&}myself{\\1c&HEEF2F6&}
Dialogue: 1,0:00:13.62,0:00:17.58,Aff,,0,0,0,,{\\pos(540,1440)}I love the way I feel\\Nin my own skin
`;

test('captions: tags, line breaks and title styles are ignored', () => {
  assert.deepEqual(captionWords(ass), words('I love myself I love the way I feel in my own skin'));
});

test('captions: diff names missing and extra words', () => {
  const r = diffWords(words('I love myself up up'), words('I love up up up'));
  assert.deepEqual(r.missing.map((m) => m.split(' ')[0]), ['myself']);
  assert.deepEqual(r.extra, ['up']);
  assert.deepEqual(diffWords(words('a b c'), words('a b c')), { missing: [], extra: [] });
});

test('safe zone: cues at y 1440 pass; a two-line cue at y 1620 is flagged', () => {
  assert.equal(checkSafeZone(ass, 'x')[0].level, 'ok');
  assert.equal(checkSafeZone(ass.replace('540,1440)}I love the', '540,1620)}I love the'), 'x')[0].level, 'warn');
});

test('the mix report gives the base every cut is held to: the locked note, or the protocol base the mixer kept', () => {
  assert.equal(mixBaseHz({ key: { locked_to: 'D4 (293.665 Hz)', protocol_base_hz: 300 } }), 293.665);
  assert.equal(mixBaseHz({ key: { protocol_base_hz: 360, kept_protocol_base_reason: 'key unclear (G minor vs D# major)' } }), 360);
  assert.equal(mixBaseHz({ key: { protocol_base_hz: 360 } }), undefined);
  assert.equal(mixBaseHz({}), undefined);
});

test('a cut is held to the base of its mix even when it sounds clearly in another key; the full version checks its own key', () => {
  const spec = resolveBinaural({ protocol: 'NeuroBlade' } as Parameters<typeof resolveBinaural>[0]);
  const aSharp = { tonic: 10, mode: 'major', name: 'A# major', score: 0.9, runner_up: 'D# major', margin: 0.5 } as ReturnType<typeof detectKey>;
  const unclear = { ...aSharp, margin: 0 };
  assert.equal(expectedTones(spec, 'short', 360, () => aSharp).spec.left_hz, 360);
  assert.equal(expectedTones(spec, 'short', 360, () => aSharp).spec.right_hz, 376);
  assert.notEqual(expectedTones(spec, 'short', undefined, () => aSharp).spec.left_hz, 360);
  assert.notEqual(expectedTones(spec, 'full', 360, () => aSharp).spec.left_hz, 360);
  assert.equal(expectedTones(spec, 'full', 293.665, () => unclear).spec.left_hz, 293.665);
  assert.equal(expectedTones(spec, 'full', undefined, () => unclear).how, 'protocol base');
});

const hasFfmpeg = spawnSync('ffmpeg', ['-version']).status === 0;
test('a cut is judged on the base it was mixed at: the right tones pass, tones mixed at another base still fail', { skip: hasFfmpeg ? false : 'needs ffmpeg' }, () => {
  const dir = mkdtempSync(join(tmpdir(), 'freq-cut-'));
  try {
    const file = join(dir, 'cut.mp4');
    // An A# major chord in both ears under a 360 / 376 Hz pair: on its own the clip reads as A# major, not the mix's base.
    const chord = [116.541, 233.082, 293.665, 349.228, 466.164].map((f) => `0.05*sin(2*PI*${f}*t)`).join('+');
    execFileSync('ffmpeg', ['-v', 'error', '-y', '-f', 'lavfi', '-i', 'color=black:s=108x192:r=24:d=24', '-f', 'lavfi',
      '-i', `aevalsrc='${chord}+0.04*sin(2*PI*360*t)|${chord}+0.04*sin(2*PI*376*t)':s=48000:d=24`, '-shortest', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '320k', file]);
    const post = { binaural: { protocol: 'NeuroBlade' } } as unknown as Parameters<typeof checkVideo>[2];
    const tones = (base?: number) => checkVideo(file, 'short', post, base).find((x) => x.name === 'binaural tones')?.level;
    assert.equal(tones(360), 'ok');
    assert.equal(tones(349.228), 'fail');
  } finally { rmSync(dir, { recursive: true, force: true }); }
});

test('every scheduled or posted FREQ cover from 005 on matches the approved look (FREQ_COVERS.md)', () => {
  const kits = readdirSync('posts/freq').filter((f) => f.endsWith('.json')).map((f) => JSON.parse(readFileSync(`posts/freq/${f}`, 'utf8')))
    .filter((k) => Number.parseInt(k.posting, 10) >= QC.coverLookFrom && k.status !== 'draft'); // drafts still hold the old marble covers until their film exists
  assert.ok(kits.length >= 2);
  for (const k of kits) for (const kind of ['horizontal', 'vertical'] as const) {
    const r = checkCoverLook(k.cover[kind], kind);
    assert.equal(r.level, 'ok', `FREQ ${k.posting}: ${r.detail}`);
  }
});

test('the cover check rejects the older styles', () => {
  const at = 'assets/covers/FREQ_006_I_WAKE_UP_WITH_PURPOSE_AND_FINISH_WITH_PRIDE_affirmations';
  for (const kind of ['horizontal', 'vertical'] as const) {
    assert.equal(checkCoverLook(`${at}_${kind}.jpg`, kind).level, 'fail', `yellow ${kind}`);
    assert.equal(checkCoverLook(`assets/covers/FREQ_008_MY_VOICE_MATTERS_${kind}.jpg`, kind).level, 'fail', `marble ${kind}`);
  }
});
