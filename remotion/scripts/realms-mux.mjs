#!/usr/bin/env node
// Finish a REALMS render for upload: put the release audio under the picture and encode it the way phones expect.
//
//   node scripts/realms-mux.mjs <NNN_NAME> <full|vertical|cut3m|short> <video.mp4> <audio.wav|flac> <out.mp4>
//
// Render the picture with --muted (a high-quality master, e.g. --crf=12), then run this with the binaural mix from
// `npm run freq:binaural` (see realms/README.md, Labeling).
//   Picture: re-encoded once to H.264 yuv420p in TV range, BT.709 (Remotion writes full-range yuvj420p, which some
//            phones show washed out or with crushed gold).
//   Audio:   the finished mix (song + bed together) with realm.json release.gainDb applied, so the bed stays the same
//            distance under the song and the binaural tones are untouched. AAC 320k, 48 kHz.
//   head:    realm.head seconds of the song are skipped at the start of the full and vertical videos (their masters
//            start there), so their audio starts there too.
//   cut3m:   the under-3:00 cut for Reels, TikTok and Facebook, taken from the vertical master: release.cut3m.start
//            (default 0) to release.cut3m.end, with picture and sound fading out over release.cut3m.fade seconds
//            (0 = no fade, for a song that ends on its own).
//   short:   the audio is trimmed to the Short's window from song.json, so it matches the frames exactly; with
//            release.shortFade, picture and sound fade out over that many seconds at the end.

import { execFileSync } from 'node:child_process';
import { existsSync, readFileSync } from 'node:fs';
import { join } from 'node:path';

const FORMATS = ['full', 'vertical', 'cut3m', 'short'];
const [id, format, video, audio, out] = process.argv.slice(2);
if (!out || !FORMATS.includes(format) || !existsSync(video) || !existsSync(audio)) {
  console.error(`Usage: node scripts/realms-mux.mjs <NNN_NAME> <${FORMATS.join('|')}> <video.mp4> <audio> <out.mp4>`);
  process.exit(1);
}
const song = JSON.parse(readFileSync(join('public', 'realms', id, 'song.json'), 'utf8'));
const release = song.realm.release ?? {};
const gain = release.gainDb ?? 0;
const head = song.realm.head ?? 0;
const cutStart = format === 'cut3m' ? release.cut3m?.start ?? 0 : 0;
if (format === 'cut3m' && cutStart < head) { console.error(`release.cut3m.start ${cutStart} is before realm.head ${head}`); process.exit(1); }
// Where the audio starts in the song. The short's master already starts at its window; the full and vertical masters
// start at realm.head; cut3m seeks the vertical master (which starts at head) to its own start.
const start = format === 'short' ? song.shortWindow.start : format === 'cut3m' ? cutStart : head;
const videoSeek = format === 'cut3m' ? cutStart - head : 0;
const probe = (file, entry) =>
  Number(execFileSync('ffprobe', ['-v', 'error', '-show_entries', entry, '-of', 'csv=p=0', file], { encoding: 'utf8' }).trim());
let dur = probe(video, 'format=duration');

const vf = ['scale=in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int', 'format=yuv420p'];
const af = [`volume=${gain.toFixed(2)}dB`, 'apad'];
if (format === 'cut3m') {
  const cut = release.cut3m;
  if (!cut) { console.error('realm.json has no release.cut3m'); process.exit(1); }
  dur = Math.min(dur + head, cut.end) - cutStart;
  if (cut.fade > 0) {
    vf.unshift(`fade=t=out:st=${(dur - cut.fade).toFixed(3)}:d=${cut.fade}`);
    af.push(`afade=t=out:st=${(dur - cut.fade).toFixed(3)}:d=${cut.fade}`);
  }
}
if (format === 'short' && release.shortFade > 0) {
  vf.unshift(`fade=t=out:st=${(dur - release.shortFade).toFixed(3)}:d=${release.shortFade}`);
  af.push(`afade=t=out:st=${(dur - release.shortFade).toFixed(3)}:d=${release.shortFade}`);
}

execFileSync(
  'ffmpeg',
  [
    '-v', 'error', '-y',
    '-ss', videoSeek.toFixed(6), '-i', video,
    '-ss', start.toFixed(6), '-i', audio,
    '-map', '0:v:0', '-map', '1:a:0',
    '-t', dur.toFixed(6),
    '-vf', vf.join(','),
    '-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-profile:v', 'high',
    '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
    '-af', af.join(','),
    '-c:a', 'aac', '-b:a', '320k', '-ar', '48000',
    '-movflags', '+faststart',
    out,
  ],
  { stdio: 'inherit' },
);
console.log(`${out}: ${format}, ${dur.toFixed(2)} s, audio from ${start.toFixed(3)} s of ${audio}, ${gain >= 0 ? '+' : ''}${gain} dB`);
