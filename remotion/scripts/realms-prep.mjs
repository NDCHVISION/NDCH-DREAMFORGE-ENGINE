#!/usr/bin/env node
// Prepare one REALMS song for the RealmsMV template. Offline and free: ffmpeg only.
//
//   node scripts/realms-prep.mjs ../realms/tracks/004_GENESIS [--no-plates]
//
// From the repository root, `npm run realms:prep -- 004` does the same (scripts/realms-prep.ts).
//
// Reads the track's song (songs/*), mv/timing.json (from realms_align.py) and mv/realm.json (title, palette,
// Short window, images). Writes public/realms/<ID>/song.json (beats, per-frame loudness bands, sections,
// lyrics, config) and copies the song and any images next to it. public/realms/ is git-ignored.

import { execFileSync } from 'node:child_process';
import { copyFileSync, existsSync, mkdirSync, readdirSync, readFileSync, writeFileSync } from 'node:fs';
import { basename, extname, join, resolve } from 'node:path';

const SR = 11025;

const argv = process.argv.slice(2);
// --no-plates: a "video" world's plates are rendered files (git-ignored). Without them, song.json is still complete for
// timing and QC (realms:qc never reads the plates), but Remotion can't render the picture from it.
const noPlates = argv.includes('--no-plates');
const trackDir = resolve(argv.find((a) => !a.startsWith('--')) ?? '');
if (!existsSync(join(trackDir, 'mv', 'timing.json'))) {
  console.error('Usage: node scripts/realms-prep.mjs <realms/tracks/NNN_NAME> [--no-plates]  (run realms_align.py first)');
  process.exit(1);
}
const id = basename(trackDir);
const timing = JSON.parse(readFileSync(join(trackDir, 'mv', 'timing.json'), 'utf8'));
const realm = JSON.parse(readFileSync(join(trackDir, 'mv', 'realm.json'), 'utf8'));
// 30 fps by default; a realm whose picture is drawn at 24 fps (an animate plate) renders at 24. Nothing else is allowed.
const FPS = realm.fps === 24 ? 24 : 30;
if (realm.fps !== undefined && realm.fps !== 24 && realm.fps !== 30) { console.error(`realm.json fps must be 24 or 30, not ${realm.fps}`); process.exit(1); }
// Prefer the lossless master when there is one.
const rank = (f) => ['.wav', '.flac', '.m4a', '.mp3'].indexOf(extname(f).toLowerCase());
const songFile = readdirSync(join(trackDir, 'songs'))
  .filter((f) => rank(f) >= 0)
  .sort((a, b) => rank(a) - rank(b) || a.localeCompare(b))[0];
const songPath = join(trackDir, 'songs', songFile);

// Decode one band to mono float32 at SR.
const band = (filter) => {
  const args = ['-loglevel', 'error', '-i', songPath, '-ac', '1', '-ar', String(SR)];
  if (filter) args.push('-af', filter);
  args.push('-f', 'f32le', '-');
  const buf = execFileSync('ffmpeg', args, { maxBuffer: 1 << 30 });
  return new Float32Array(buf.buffer, buf.byteOffset, buf.byteLength / 4);
};

const hop = SR / FPS;
const rmsFrames = (x) => {
  const n = Math.floor(x.length / hop);
  const out = new Float32Array(n);
  for (let i = 0; i < n; i++) {
    let s = 0;
    const a = Math.floor(i * hop);
    const b = Math.floor((i + 1) * hop);
    for (let j = a; j < b; j++) s += x[j] * x[j];
    out[i] = Math.sqrt(s / (b - a));
  }
  return out;
};
// Scale so the 97th percentile is 1, then clamp.
const normalise = (e) => {
  const sorted = Array.from(e).sort((p, q) => p - q);
  const ref = sorted[Math.floor(sorted.length * 0.97)] || 1;
  return Array.from(e, (v) => Math.min(1, v / ref));
};
// Light smoothing with a fast attack and slower release, so pulses read as hits, not flicker.
const follow = (e, release = 0.82) => {
  const out = [];
  let v = 0;
  for (const x of e) {
    v = x > v ? x : v * release + x * (1 - release);
    out.push(+v.toFixed(3));
  }
  return out;
};

console.log(`Analysing ${songFile}…`);
const full = normalise(rmsFrames(band(null)));
const lowRaw = normalise(rmsFrames(band('lowpass=f=160,lowpass=f=160')));
const high = normalise(rmsFrames(band('highpass=f=3000,highpass=f=3000')));
const nFrames = full.length;
const duration = nFrames / FPS;

// Beat grid: onset strength from the low band, a fixed tempo (from realm.json or 104), best phase.
const onset = lowRaw.map((v, i) => Math.max(0, v - (lowRaw[i - 1] ?? 0)) + 0.5 * Math.max(0, full[i] - (full[i - 1] ?? 0)));
// realm.json's bpm is a hint; the exact tempo is searched within ±1.5 BPM so the grid doesn't drift over 3 minutes.
const hint = realm.bpm ?? estimateBpm(onset);
const gridScore = (bpmTry, p) => {
  const per = (60 / bpmTry) * FPS;
  let score = 0;
  for (let f = p; f < nFrames; f += per) {
    const k = Math.round(f);
    score += Math.max(onset[k - 1] ?? 0, onset[k] ?? 0, onset[k + 1] ?? 0);
  }
  return score;
};
let best = { bpm: hint, phase: 0, score: -1 };
for (let b = hint - 1.5; b <= hint + 1.5; b += 0.02) {
  const per = (60 / b) * FPS;
  for (let p = 0; p < per; p += 0.5) {
    const score = gridScore(b, p);
    if (score > best.score) best = { bpm: b, phase: p, score };
  }
}
const bpm = +best.bpm.toFixed(2);
const period = (60 / best.bpm) * FPS;
const beats = [];
for (let f = best.phase; f < nFrames; f += period) beats.push(+(f / FPS).toFixed(3));
// Downbeats: the bar phase where the first chorus lands (hooks start on the one); without a chorus, the phase
// (mod 4) with the most low-band energy.
const firstChorus = timing.sections.find((s) => /chorus/i.test(s.name) && s.start != null);
let down;
if (firstChorus) {
  const i = beats.findIndex((t) => t > firstChorus.start + 0.12);
  down = (Math.max(0, i - 1) + 4) % 4;
} else {
  const bar = [0, 0, 0, 0];
  beats.forEach((t, i) => (bar[i % 4] += lowRaw[Math.round(t * FPS)] ?? 0));
  down = bar.indexOf(Math.max(...bar));
}
const downbeats = beats.filter((_, i) => i % 4 === down);

function estimateBpm(o) {
  let bestLag = 0;
  let bestVal = -1;
  for (let bpmTry = 70; bpmTry <= 160; bpmTry += 0.5) {
    const lag = (60 / bpmTry) * FPS;
    let s = 0;
    for (let i = 0; i + lag < o.length; i++) s += o[i] * o[Math.round(i + lag)];
    if (s > bestVal) {
      bestVal = s;
      bestLag = bpmTry;
    }
  }
  return bestLag;
}

const outDir = join(resolve('public'), 'realms', id);
mkdirSync(outDir, { recursive: true });
const audioName = `song${extname(songFile).toLowerCase()}`;
copyFileSync(songPath, join(outDir, audioName));
const images = (realm.images ?? []).map((img) => {
  const name = basename(img.file);
  copyFileSync(join(trackDir, 'mv', img.file), join(outDir, name));
  return { ...img, file: `realms/${id}/${name}` };
});
// A drawn picture plate (world "video"): one per frame shape, paths relative to the repository root. Copied next to
// the song so Remotion can read it; the plate is the whole picture, and the template lays the captions, the flat mark
// and the title card over it.
const repoRoot = resolve(trackDir, '..', '..', '..');
if (realm.world === 'video' && noPlates) console.warn('--no-plates: plates left out; this song.json is for timing and QC, not for rendering.');
const plates = realm.world === 'video' && !noPlates
  ? Object.fromEntries(['full', 'vertical'].map((k) => {
      const src = realm.plates?.[k];
      if (!src || !existsSync(join(repoRoot, src))) { console.error(`realm.json world "video" needs plates.${k} (a rendered plate, repo-relative): ${src ?? 'missing'}`); process.exit(1); }
      copyFileSync(join(repoRoot, src), join(outDir, `plate_${k}.mp4`));
      return [k, `realms/${id}/plate_${k}.mp4`];
    }))
  : undefined;

// The Short's window: from the beat at (or just before) the chosen line, whole bars, so the loop point is musical.
// Stored here so the render and realms-mux.mjs use the same seconds.
const shortWindow = (() => {
  const s = realm.short?.start ?? 0;
  const startBeat = [...beats].reverse().find((b) => b <= s + 0.05) ?? s;
  const i = beats.indexOf(startBeat);
  // An explicit end (seconds) keeps the Short's length exact, e.g. 2:08-3:07 = 59 s; otherwise whole bars.
  const end = realm.short?.end !== undefined
    ? Math.min(duration, startBeat + (realm.short.end - s))
    : beats[i + (realm.short?.bars ?? 8) * 4] ?? Math.min(duration, startBeat + 30);
  return { start: +startBeat.toFixed(3), end: +end.toFixed(3) };
})();

const song = {
  id,
  fps: FPS,
  duration: +duration.toFixed(3),
  audio: `realms/${id}/${audioName}`,
  bpm,
  beats,
  downbeats,
  env: { full: follow(full), low: follow(lowRaw, 0.7), high: follow(high, 0.6) },
  sections: timing.sections,
  lines: timing.lines,
  realm: { ...realm, images, ...(plates ? { plates } : {}) },
  shortWindow,
};
writeFileSync(join(outDir, 'song.json'), JSON.stringify(song));
console.log(`${id}: ${duration.toFixed(1)} s, ${bpm} BPM, ${beats.length} beats, ${downbeats.length} bars -> ${outDir}`);
