/** npm run flash:check -- film.mp4 [more.mp4]   Exits 1 if any film flashes more than three times in a second (lib/flash-check.ts). */
import { spawnSync } from 'node:child_process';
import { FLASH_H, FLASH_W, flashCheck, luminance } from '../lib/flash-check.ts';

const files = process.argv.slice(2).filter((a) => !a.startsWith('--'));
if (!files.length) { console.error('usage: npm run flash:check -- <film.mp4> [more.mp4]'); process.exit(2); }
let bad = 0;
for (const file of files) {
  const probe = spawnSync('ffprobe', ['-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=avg_frame_rate', '-of', 'csv=p=0', file], { encoding: 'utf8' });
  const [a, b] = (probe.stdout || '').trim().split('/').map(Number);
  const fps = a / (b || 1);
  if (probe.status !== 0 || !Number.isFinite(fps) || fps <= 0) { console.error(`${file}: cannot read the frame rate. ${probe.stderr}`); bad++; continue; }
  const r = spawnSync('ffmpeg', ['-loglevel', 'error', '-i', file, '-vf', `scale=${FLASH_W}:${FLASH_H}:flags=area`, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], { maxBuffer: 2 ** 31 - 1 });
  if (r.status !== 0 || !r.stdout.length) { console.error(`${file}: cannot decode. ${r.stderr}`); bad++; continue; }
  const size = FLASH_W * FLASH_H * 3, frames: Float32Array[] = [];
  for (let o = 0; o + size <= r.stdout.length; o += size) frames.push(luminance(r.stdout.subarray(o, o + size)));
  const c = flashCheck(frames, fps);
  console.log(`${c.ok ? 'PASS' : 'FAIL'}  ${file}: at most ${c.worst} flashes in a second (limit 3)`);
  for (const w of c.windows) console.log(`      over the limit from ${Math.max(0, w.from / fps - 1).toFixed(1)}s to ${(w.to / fps).toFixed(1)}s (${w.worst})`);
  if (!c.ok) bad++;
}
process.exit(bad ? 1 : 0);
