/**
 * REALMS release gate: the FREQ checks (lib/freq-qc.ts) plus what a REALMS music video adds. Run it on the exact
 * files you will upload; post only on READY.
 *
 *   npm run realms:qc -- 004 --youtube <…_youtube.mp4> --vertical <…_vertical.mp4> --cut3m <…_cut3m.mp4> --hook <…_hook.mp4> --short <…_short.mp4>
 *
 * Reads posts/realms/<NNN>_<REALM>.json, realms/tracks/<NNN>_<REALM>/lyrics.txt and the template's
 * remotion/public/realms/<NNN>_<REALM>/song.json (the timing the captions are drawn from).
 * Writes renders/realms/QC_REALMS_<NNN>.md. Exit code: 0 READY (or READY after review), 1 NOT READY.
 */
import { execFileSync } from 'node:child_process';
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { REALMS_DIR, findPost, label, loadPosts } from '../lib/post-kit.ts';
import { MANUAL, checkCovers, checkPost, checkVideo, diffWords, renderReport, words, type Check } from '../lib/freq-qc.ts';

const args = process.argv.slice(2);
const opt = (k: string) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : undefined; };
const post = findPost(loadPosts(REALMS_DIR), `realms ${args[0]}`);
if (!post) { console.error(`no REALMS track ${args[0]}`); process.exit(1); }
const name = `${post.posting}_${post.title.replace(/ /g, '_')}`;
const songPath = join('remotion', 'public', 'realms', name, 'song.json');
const song = JSON.parse(readFileSync(songPath, 'utf8'));
const release = song.realm.release ?? {};

type Role = 'youtube' | 'vertical' | 'cut3m' | 'hook' | 'short';
// What each file should be: frame size and the song window it covers.
const SPEC: Record<Role, { w: number; h: number; from: number; to: number; gate: 'full' | 'short' }> = {
  youtube: { w: 1920, h: 1080, from: 0, to: song.duration, gate: 'full' },
  vertical: { w: 1080, h: 1920, from: 0, to: song.duration, gate: 'full' },
  cut3m: { w: 1080, h: 1920, from: release.cut3m?.start ?? 0, to: Math.min(release.cut3m?.end ?? 179, song.duration), gate: 'short' },
  hook: { w: 1080, h: 1920, from: release.hook?.start ?? 0, to: Math.min(release.hook?.end ?? 0, song.duration), gate: 'short' },
  short: { w: 1080, h: 1920, from: song.shortWindow.start, to: song.shortWindow.end, gate: 'short' },
};
const c = (area: string, n: string, level: Check['level'], detail: string): Check => ({ area, name: n, level, detail });

function checkRealmsVideo(path: string, role: Role): Check[] {
  const area = `${role} video`;
  const s = SPEC[role];
  const j = JSON.parse(execFileSync('ffprobe', ['-v', 'error', '-show_streams', '-show_format', '-of', 'json', path], { encoding: 'utf8' }));
  const v = j.streams.find((x: { codec_type: string }) => x.codec_type === 'video');
  const dur = Number(j.format.duration), want = s.to - s.from;
  return [
    v.width === s.w && v.height === s.h ? c(area, 'frame', 'ok', `${v.width}×${v.height}`) : c(area, 'frame', 'fail', `${v.width}×${v.height}: want ${s.w}×${s.h}`),
    v.color_range === 'tv' && v.color_space === 'bt709'
      ? c(area, 'colour range', 'ok', 'TV range, BT.709')
      : c(area, 'colour range', 'fail', `${v.color_range ?? '?'} ${v.color_space ?? '?'}: re-encode as yuv420p TV range, BT.709 (remotion/scripts/realms-mux.mjs)`),
    Math.abs(dur - want) < 0.1
      ? c(area, 'cut', 'ok', `${fmt(s.from)}–${fmt(s.to)} (${dur.toFixed(1)} s)`)
      : c(area, 'cut', 'fail', `${dur.toFixed(1)} s: want ${fmt(s.from)}–${fmt(s.to)} (${want.toFixed(1)} s)`),
    ...checkCuesInWindow(role),
    ...(role === 'cut3m' || role === 'hook' ? checkOpensOnHook(role) : []),
  ];
}

/**
 * Reels, TikTok and Facebook cuts open on the hook (GROWTH_PLAYBOOK.md): frame one shows a sung hook line, not
 * an intro or a title card. The hook clip runs 15 to 25 s.
 */
function checkOpensOnHook(role: 'cut3m' | 'hook'): Check[] {
  const s = SPEC[role], area = `${role} video`;
  const hooks: string[] = (song.realm.hook ?? []).map((h: string) => h.toLowerCase());
  const first = song.lines.find((l: { end: number }) => l.end > s.from + 0.05);
  const onHook = first && first.start - s.from <= 0.3 && first.start - s.from >= -0.2 && words(first.text).some((w) => hooks.includes(w));
  const out = [onHook
    ? c(area, 'opens on the hook', 'ok', `frame one shows "${first.text}" (sung from ${fmt(first.start)})`)
    : c(area, 'opens on the hook', 'fail', `starts at ${fmt(s.from)}; set release.${role}.start to the start of a sung hook line (first line in the cut: "${first?.text ?? 'none'}" at ${first ? fmt(first.start) : '?'})`)];
  if (role === 'hook') {
    const len = s.to - s.from;
    out.push(len >= 15 && len <= 25 ? c(area, 'hook length', 'ok', `${len.toFixed(1)} s`) : c(area, 'hook length', 'fail', `${len.toFixed(1)} s: keep the hook clip 15 to 25 s`));
  }
  return out;
}
const fmt = (t: number) => `${Math.floor(t / 60)}:${(t % 60).toFixed(1).padStart(4, '0')}`;

/** A sung line cut in half by the window would show captions without their audio, or the reverse. */
function checkCuesInWindow(role: Role): Check[] {
  const s = SPEC[role];
  const split = song.lines.filter((l: { start: number; end: number }) => (l.start < s.from && l.end > s.from) || (l.start < s.to && l.end > s.to));
  return [split.length
    ? c(`${role} video`, 'captions in the cut', 'warn', `${split.length} line(s) cross the cut: ${split.map((l: { text: string }) => `"${l.text}"`).join(', ')}`)
    : c(`${role} video`, 'captions in the cut', 'ok', 'no sung line crosses the cut; captions come from the same timing as the audio')];
}

/** The captions are drawn from song.json; every lyric word must be there, in order. */
function checkLyrics(): Check[] {
  const sheet = join('realms', 'tracks', name, 'lyrics.txt');
  if (!existsSync(sheet)) return [c('captions', 'match lyric sheet', 'warn', `add ${sheet}`)];
  const sung = readFileSync(sheet, 'utf8').split('\n').filter((l) => !/^\s*\[.*\]\s*$/.test(l)).join(' ');
  const { missing, extra } = diffWords(words(sung), words(song.lines.map((l: { text: string }) => l.text).join(' ')));
  return [missing.length || extra.length
    ? c('captions', 'match lyric sheet', 'warn', `${missing.length} sheet word(s) not captioned${missing.length ? ` (first: ${missing.slice(0, 4).join(', ')})` : ''}, ${extra.length} extra${extra.length ? ` (${extra.slice(0, 4).join(', ')})` : ''}`)
    : c('captions', 'match lyric sheet', 'ok', 'every lyric word is captioned, in order, with nothing extra')];
}

// The base the track's binaural layer was actually locked to, from its mix report (e.g. "D4 (293.665 Hz)").
const binReport = join('realms', 'tracks', name, `binaural_${(post.binaural?.protocol ?? '').toLowerCase()}.report.json`);
const mixedBaseHz = existsSync(binReport) ? Number(/\(([\d.]+) Hz\)/.exec(JSON.parse(readFileSync(binReport, 'utf8')).key?.locked_to ?? '')?.[1]) || undefined : undefined;

const checks: Check[] = [...checkPost(post), ...checkCovers(post), ...checkLyrics()];
for (const role of ['youtube', 'vertical', 'cut3m', 'hook', 'short'] as const) {
  const v = opt(`--${role}`);
  if (!v) { checks.push(c(`${role} video`, 'present', 'fail', `pass --${role} <file.mp4>`)); continue; }
  checks.push(...checkVideo(resolve(v), SPEC[role].gate, post, mixedBaseHz).map((x) => ({ ...x, area: `${role} video` })), ...checkRealmsVideo(resolve(v), role));
}

// The by-eye checks, worded from this realm's own data: its beat, its first hook line and its corner mark.
// The beat, not a carrier tone: "9 Hz beat (alpha)" or "9 Hz alpha".
const beatHz = /([\d.]+) Hz (?:beat|delta|theta|alpha|beta)/.exec(song.realm.subtitle ?? '')?.[1];
const hooks: string[] = (song.realm.hook ?? []).map((h: string) => h.toLowerCase());
const hookLine = song.lines.find((l: { text: string }) => words(l.text).some((w) => hooks.includes(w)));
const mark = song.realm.mark ?? {};
const shade = (f?: string) => (f ?? '').match(/flat_(\w+)\.svg/)?.[1] ?? 'gold';
const markLine = mark && mark.bright && mark.bright !== mark.dark && (mark.brightFrom ?? 0) < song.duration
  ? `The corner mark stays visible all through, including after it turns ${shade(mark.bright)} at ${fmt(mark.brightFrom)}.`
  : `The corner mark stays visible all through (${shade(mark.dark)} throughout).`;
MANUAL.splice(0, MANUAL.length,
  'Watch the full vertical once on a phone, with headphones, start to finish.',
  `One-earbud test: the ${beatHz ? `${beatHz} Hz ` : ''}beat disappears with one earbud out.`,
  hookLine
    ? `The hook captions ("${hookLine.text}", from ${fmt(hookLine.start)}) read at arm's length, and so do the dimmed words.`
    : 'The hook captions read at arm\'s length, and so do the dimmed words.',
  markLine,
  'Look at the covers at thumbnail size (about 200 px wide).',
);
const report = renderReport(`${label(post)} ${post.title}`, checks);
mkdirSync('renders/realms', { recursive: true });
const out = join('renders/realms', `QC_REALMS_${post.posting}.md`);
writeFileSync(out, report);
console.log(report);
console.log(`report: ${out}`);
process.exit(checks.some((x) => x.level === 'fail') ? 1 : 0);
