/**
 * Add the HyperFrames end card (lib/end-card.ts) to a finished reel, in place.
 *
 *   npx tsx scripts/end-card.ts --video /tmp/<ID>_FINAL.mp4 --seed <seed.json> \
 *     [--selection output/music_intelligence/<ID>/selection_report.json]
 *
 * 1. Fills hyperframes/end-card-template with the seed's number, title and line, timed to the reel.
 * 2. Renders it (picture only) with the reel underneath and its last frame held 2 s, or the reel's own
 *    reels/express/presets/<REEL_ID>/hold.mp4 when it has one.
 * 3. Audio: the reel's own mix to its end, then the same Suno track continued from where the mix
 *    left off (window start + reel length), gain-matched over the last second, 0.5 s crossfade.
 *    With no Suno selection, the reel's audio fades out over the hold.
 * 4. Muxes and replaces the video. The workflow masters and loop-checks it afterwards.
 * Exit 0 with a note when the seed has `end_card: false` or no title.
 */
import { execFileSync } from 'node:child_process';
import { copyFileSync, cpSync, existsSync, mkdtempSync, readFileSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { END_CARD_HOLD_SECS, fillEndCardTemplate, resolveEndCard } from '../lib/end-card.ts';

const args = process.argv.slice(2);
const arg = (name: string) => {
  const i = args.indexOf(`--${name}`);
  return i >= 0 ? args[i + 1] : undefined;
};
const video = resolve(arg('video') ?? '');
const seedPath = arg('seed');
const selectionPath = arg('selection');
if (!existsSync(video) || !seedPath) throw new Error('usage: end-card.ts --video <final.mp4> --seed <seed.json> [--selection <selection_report.json>]');

const seed = JSON.parse(readFileSync(seedPath, 'utf8')) as Record<string, unknown>;
const card = resolveEndCard(seed);
if (!card) {
  console.log('end card: off for this seed (end_card: false, or no episode_name)');
  process.exit(0);
}

const run = (cmd: string, a: string[], cwd?: string) => execFileSync(cmd, a, { cwd, stdio: ['ignore', 'pipe', 'inherit'] }).toString();
const ffprobeDur = (f: string) => Number(run('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]).trim());
const rms = (f: string, ss: number, t: number) => {
  const buf = execFileSync('ffmpeg', ['-v', 'error', '-ss', String(ss), '-t', String(t), '-i', f, '-ac', '1', '-f', 'f32le', '-']);
  const x = new Float32Array(buf.buffer, buf.byteOffset, Math.floor(buf.byteLength / 4));
  let s = 0;
  for (const v of x) s += v * v;
  return Math.sqrt(s / Math.max(1, x.length));
};

const reelSecs = ffprobeDur(video);
// Render at the reel's own frame rate. HyperFrames defaults to 30, which turned every 24 fps reel into
// 30 fps by repeating one frame in four: a judder on every camera move (035 BACKWASH, 034 ANECHOIC).
const reelFps = run('ffprobe', ['-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=r_frame_rate', '-of', 'csv=p=0', video]).trim();
if (!/^\d+(\/\d+)?$/.test(reelFps)) throw new Error(`end card: unreadable frame rate "${reelFps}"`);
const total = reelSecs + END_CARD_HOLD_SECS;
const work = mkdtempSync(join(tmpdir(), 'end-card-'));
const proj = join(work, 'project');
cpSync('hyperframes/end-card-template', proj, { recursive: true });
cpSync(video, join(proj, 'assets', 'reel.mp4'));
run('ffmpeg', ['-v', 'error', '-y', '-sseof', '-0.15', '-i', video, '-update', '1', '-q:v', '1', join(proj, 'assets', 'last_frame.png')]);
const holdClip = join('reels', 'express', 'presets', String(seed.reel_id ?? ''), 'hold.mp4');
const movingHold = existsSync(holdClip);
if (movingHold) {
  const secs = ffprobeDur(holdClip);
  if (secs < END_CARD_HOLD_SECS - 0.05) throw new Error(`end card: ${holdClip} is ${secs.toFixed(2)} s, needs ${END_CARD_HOLD_SECS} s`);
  cpSync(holdClip, join(proj, 'assets', 'hold.mp4'));
  console.log(`end card: holding on ${holdClip}`);
}
const tpl = join(proj, 'index.html');
writeFileSync(tpl, fillEndCardTemplate(readFileSync(tpl, 'utf8'), card, reelSecs, movingHold));
console.log(`end card: ${card.number} / ${card.title}${card.line ? ` / ${card.line}` : ''}; reel ${reelSecs.toFixed(2)} s -> ${total.toFixed(2)} s`);

const picture = join(work, 'card.mp4');
execFileSync('npx', ['--yes', 'hyperframes@0.10.10', 'render', '-q', 'delivery', '--crf', '16', '--fps', reelFps, '-o', picture], { cwd: proj, stdio: 'inherit' });

// Audio
const reelWav = join(work, 'reel.wav');
run('ffmpeg', ['-v', 'error', '-y', '-i', video, '-vn', '-ac', '2', '-ar', '48000', reelWav]);
const audio = join(work, 'audio.wav');
let track: string | undefined;
let windowStart = 0;
if (selectionPath && existsSync(selectionPath)) {
  const sel = JSON.parse(readFileSync(selectionPath, 'utf8')) as { selected_track_path?: string; selected_window?: { start_seconds?: number } };
  if (sel.selected_track_path && existsSync(sel.selected_track_path) && typeof sel.selected_window?.start_seconds === 'number') {
    track = sel.selected_track_path;
    windowStart = sel.selected_window.start_seconds;
  }
}
const xf = 0.5;
if (track && windowStart + reelSecs - xf >= 1 && ffprobeDur(track) >= windowStart + total + 0.5) {
  // Bed continues from where the reel's mix left off; overlap the reel's last 0.5 s.
  const bedFrom = windowStart + reelSecs - xf;
  const bedWav = join(work, 'bed.wav');
  run('ffmpeg', ['-v', 'error', '-y', '-ss', String(Math.max(0, bedFrom - 1)), '-t', String(END_CARD_HOLD_SECS + xf + 1), '-i', track, '-ac', '2', '-ar', '48000', bedWav]);
  const gainDb = 20 * Math.log10(Math.max(1e-6, rms(reelWav, reelSecs - 1, 0.9)) / Math.max(1e-6, rms(bedWav, 0, 0.9)));
  const g = Math.max(-24, Math.min(12, gainDb));
  console.log(`end card: bed continued from ${bedFrom.toFixed(2)} s of the chosen track, gain ${g.toFixed(2)} dB`);
  run('ffmpeg', ['-v', 'error', '-y', '-i', reelWav, '-i', bedWav, '-filter_complex',
    `[1:a]volume=${g.toFixed(2)}dB,atrim=start=1,asetpts=PTS-STARTPTS[b];[0:a]atrim=0:${reelSecs},asetpts=PTS-STARTPTS[a];[a][b]acrossfade=d=${xf}:c1=tri:c2=tri[o]`,
    '-map', '[o]', audio]);
} else {
  console.log('end card: no Suno track to continue; the reel audio fades out over the hold');
  run('ffmpeg', ['-v', 'error', '-y', '-i', reelWav, '-af', `apad=whole_dur=${total},afade=t=out:st=${Math.max(0, reelSecs - 0.5)}:d=${END_CARD_HOLD_SECS + 0.5}`, audio]);
}

const out = join(work, 'final.mp4');
run('ffmpeg', ['-v', 'error', '-y', '-i', picture, '-i', audio, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', out]);
copyFileSync(out, video);
console.log(`end card: done, ${ffprobeDur(video).toFixed(2)} s`);
