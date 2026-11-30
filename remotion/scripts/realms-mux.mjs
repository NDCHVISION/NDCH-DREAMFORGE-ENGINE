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
//   cut3m, hook: the Reels, TikTok and Facebook cuts, rendered natively (npm run realms:cut3m / realms:hook) over
//            release.cut3m / release.hook in realm.json. The picture already fades back into its first frame, so
//            only the sound fades out, over release.<cut>.fade seconds (the picture never fades to black).
//   short:   the audio is trimmed to the Short's window from song.json, so it matches the frames exactly; with
//            release.shortFade, picture and sound fade out over that many seconds at the end.

import { execFileSync } from 'node:child_process';
import { existsSync, readFileSync } from 'node:fs';
import { join } from 'node:path';

const FORMATS = ['full', 'vertical', 'cut3m', 'hook', 'short'];
const [id, format, video, audio, out] = process.argv.slice(2);
if (!out || !FORMATS.includes(format) || !existsSync(video) || !existsSync(audio)) {
  console.error(`Usage: node scripts/realms-mux.mjs <NNN_NAME> <${FORMATS.join('|')}> <video.mp4> <audio> <out.mp4>`);
  process.exit(1);
}
const song = JSON.parse(readFileSync(join('public', 'realms', id, 'song.json'), 'utf8'));
const release = song.realm.release ?? {};
const gain = release.gainDb ?? 0;
const reel = format === 'cut3m' || format === 'hook' ? release[format] : undefined;
if ((format === 'cut3m' || format === 'hook') && !reel) { console.error(`realm.json has no release.${format}`); process.exit(1); }
// Where the audio starts in the song: the Short's or the reel's window (its master already starts there).
const start = format === 'short' ? song.shortWindow.start : reel ? reel.start : 0;
const probe = (file, entry) =>
  Number(execFileSync('ffprobe', ['-v', 'error', '-show_entries', entry, '-of', 'csv=p=0', file], { encoding: 'utf8' }).trim());
let dur = probe(video, 'format=duration');
const want = reel ? Math.min(reel.end, song.duration) - reel.start : undefined;
if (want !== undefined && Math.abs(dur - want) > 0.1) {
  console.error(`${video} is ${dur.toFixed(2)} s, but release.${format} is ${want.toFixed(2)} s: render it with npm run realms:${format}`);
  process.exit(1);
}

const vf = ['scale=in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int', 'format=yuv420p'];
// A reel window can carry its own extra gainDb when it measures quieter than the whole song (a short window
// has no loud verse to lift its average); the QC still holds it to -14 ±1 LUFS and -1 dBTP.
const af = [`volume=${(gain + (reel?.gainDb ?? 0)).toFixed(2)}dB`, 'apad'];
if (reel && reel.fade > 0) af.push(`afade=t=out:st=${(dur - reel.fade).toFixed(3)}:d=${reel.fade}`);
if (format === 'short' && release.shortFade > 0) {
  // Fade to the realm's night colour, never to full black.
  const night = (song.realm.palette?.night ?? '#1A1A1A').replace('#', '0x');
  vf.unshift(`fade=t=out:st=${(dur - release.shortFade).toFixed(3)}:d=${release.shortFade}:c=${night}`);
  af.push(`afade=t=out:st=${(dur - release.shortFade).toFixed(3)}:d=${release.shortFade}`);
}

execFileSync(
  'ffmpeg',
  [
    '-v', 'error', '-y',
    '-i', video,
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
const total = gain + (reel?.gainDb ?? 0);
console.log(`${out}: ${format}, ${dur.toFixed(2)} s, audio from ${start.toFixed(3)} s of ${audio}, ${total >= 0 ? "+" : ""}${Number(total.toFixed(2))} dB`);
