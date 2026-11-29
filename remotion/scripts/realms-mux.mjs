#!/usr/bin/env node
// Put the release audio under a REALMS render, untouched apart from the AAC encode an MP4 needs.
//
//   node scripts/realms-mux.mjs <NNN_NAME> <full|vertical|short> <video.mp4> <audio.wav|flac> <out.mp4>
//
// Render the picture with --muted, then run this with the binaural mix from `npm run freq:binaural`
// (see realms/README.md, Labeling). No filters, no loudness change: the mix is only trimmed to the
// Short's window and padded with silence if the picture runs longer. The Short's window comes from
// song.json, so it matches the frames exactly.

import { execFileSync } from 'node:child_process';
import { existsSync, readFileSync } from 'node:fs';
import { join } from 'node:path';

const [id, format, video, audio, out] = process.argv.slice(2);
if (!out || !['full', 'vertical', 'short'].includes(format) || !existsSync(video) || !existsSync(audio)) {
  console.error('Usage: node scripts/realms-mux.mjs <NNN_NAME> <full|vertical|short> <video.mp4> <audio> <out.mp4>');
  process.exit(1);
}
const song = JSON.parse(readFileSync(join('public', 'realms', id, 'song.json'), 'utf8'));
const start = format === 'short' ? song.shortWindow.start : 0;
const probe = (file, entry) =>
  Number(execFileSync('ffprobe', ['-v', 'error', '-show_entries', entry, '-of', 'csv=p=0', file], { encoding: 'utf8' }).trim());
const dur = probe(video, 'format=duration');

execFileSync(
  'ffmpeg',
  [
    '-v', 'error', '-y',
    '-i', video,
    '-ss', start.toFixed(6), '-i', audio,
    '-map', '0:v:0', '-map', '1:a:0',
    '-t', dur.toFixed(6),
    '-c:v', 'copy',
    '-af', 'apad',
    '-c:a', 'aac', '-b:a', '320k', '-ar', '48000',
    '-movflags', '+faststart',
    out,
  ],
  { stdio: 'inherit' },
);
console.log(`${out}: ${dur.toFixed(2)} s, audio from ${start.toFixed(3)} s of ${audio}`);
