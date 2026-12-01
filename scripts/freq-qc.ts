/**
 * FREQ release gate. Run it on the exact files you will upload; post only on READY.
 *
 *   npm run freq:qc -- 001 --full renders/freq/FREQ_001_..._BINAURAL.mp4 --short renders/freq/..._SHORT.mp4
 *       [--cut3m renders/freq/..._cut3m.mp4] [--hook renders/freq/..._hook.mp4]   the reel cuts, which must open on the hook
 *
 * Also reads, when present, freq/tracks/<NNN_TITLE>/: lyrics.txt (the lyric sheet as written),
 * captions_full.ass and captions_short.ass. Writes renders/freq/QC_FREQ_<NNN>.md.
 * Exit code: 0 READY (or READY after review), 1 NOT READY.
 */
import { existsSync, mkdirSync, writeFileSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { FREQ_DIR, findPost, label, loadPosts } from '../lib/post-kit.ts';
import { checkCaptions, checkCovers, checkPost, checkSafeZone, checkVideo, renderReport, type Check } from '../lib/freq-qc.ts';
import { readFileSync } from 'node:fs';
import { execFileSync } from 'node:child_process';

const args = process.argv.slice(2);
const opt = (k: string) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : undefined; };
const post = findPost(loadPosts(FREQ_DIR), `freq ${args[0]}`);
if (!post) { console.error(`no FREQ track ${args[0]}`); process.exit(1); }
const name = `${post.posting}_${post.title.replace(/'/g, '').replace(/ /g, '_')}`;
const dir = join('freq', 'tracks', name);

const checks: Check[] = [...checkPost(post), ...checkCovers(post)];
// The full mix's locked base (its binaural report), for cuts too short to call the key on their own.
const binReport = join('renders', 'freq', `FREQ_${name}_binaural.report.json`);
const mixedBaseHz = existsSync(binReport) ? Number(/\(([\d.]+) Hz\)/.exec(JSON.parse(readFileSync(binReport, 'utf8')).key?.locked_to ?? '')?.[1]) || undefined : undefined;
for (const role of ['full', 'short'] as const) {
  const v = opt(`--${role}`);
  if (v) checks.push(...checkVideo(resolve(v), role, post, mixedBaseHz));
  else checks.push({ area: `${role} video`, name: 'present', level: 'fail', detail: `pass --${role} <file.mp4>` });
}
// Optional reel cuts (GROWTH_PLAYBOOK.md, "Open on the hook"): the under-3:00 cut (captions_short.ass) and the
// 15 to 25 s hook clip (captions_hook.ass). Each must open with its first sung line already on screen.
for (const [role, file] of [['cut3m', 'captions_short.ass'], ['hook', 'captions_hook.ass']] as const) {
  const v = opt(`--${role}`);
  if (!v) continue;
  const area = `${role} video`;
  checks.push(...checkVideo(resolve(v), 'short', post, mixedBaseHz).map((x) => ({ ...x, area })));
  const caps = join(dir, file);
  if (!existsSync(caps)) { checks.push({ area, name: 'opens on the hook', level: 'fail', detail: `no ${caps}` }); continue; }
  const first = readFileSync(caps, 'utf8').split('\n').find((l) => l.startsWith('Dialogue:') && l.split(',')[3] === 'Aff');
  const onHook = !!first && first.split(',')[1] === '0:00:00.00' && !/\\fad\((?!0,)/.test(first);
  checks.push(onHook
    ? { area, name: 'opens on the hook', level: 'ok', detail: 'the first sung line is on screen from frame one, no fade-in' }
    : { area, name: 'opens on the hook', level: 'fail', detail: `${file}: the first sung line must start at 0:00:00.00 with no fade-in` });
  if (role === 'hook') {
    const len = Number(execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', v], { encoding: 'utf8' }));
    checks.push(len >= 15 && len <= 25 ? { area, name: 'hook length', level: 'ok', detail: `${len.toFixed(1)} s` } : { area, name: 'hook length', level: 'fail', detail: `${len.toFixed(1)} s: keep the hook clip 15 to 25 s` });
  }
}
const lyrics = join(dir, 'lyrics.txt');
const capsFull = join(dir, 'captions_full.ass'), capsShort = join(dir, 'captions_short.ass');
if (existsSync(lyrics) && existsSync(capsFull)) checks.push(...checkCaptions(capsFull, lyrics, 'full'));
else checks.push({ area: 'captions', name: 'lyric check', level: 'warn', detail: `add ${lyrics} and ${capsFull} to check captions against the lyric sheet` });
if (existsSync(capsShort)) checks.push(...checkSafeZone(readFileSync(capsShort, 'utf8'), 'short captions'));

const report = renderReport(`${label(post)} ${post.title}`, checks);
mkdirSync('renders/freq', { recursive: true });
const out = join('renders/freq', `QC_FREQ_${post.posting}.md`);
writeFileSync(out, report);
console.log(report);
console.log(`report: ${out}`);
process.exit(checks.some((c) => c.level === 'fail') ? 1 : 0);
