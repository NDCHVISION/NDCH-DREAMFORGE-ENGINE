/**
 * Gemini review of a finished render: Gemini watches and listens to the exact upload file and grades it
 * against the NDCH house standard (lib/gemini-review.ts), with timestamped findings and fixes.
 * See .claude/skills/gemini-review/SKILL.md for the loop (review, triage, fix, re-render, max 3 rounds).
 *
 *   npm run review:gemini -- <file.mp4> --kind reel --title "031 SAME IRON" [--round 1] [--prev <round-1.json>]
 *                            [--out reviews/<SLUG>] [--model gemini-4-neon] [--pass-bar 9] [--fps 4] [--dry-run] [--force]
 *
 * Needs GEMINI_API_KEY (paid tier: gemini-4-neon is not on the free tier) in .env or the environment.
 * --dry-run runs the machine checks and prints the prompt without calling Gemini (no key, no cost).
 * Writes <out>/round-<N>.json and round-<N>.md. Exit: 0 PASS, 1 NEEDS WORK or round cap, 2 error.
 */
import { execFileSync, spawnSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { existsSync, mkdirSync, readFileSync, statSync, writeFileSync } from 'node:fs';
import { basename, join } from 'node:path';
import {
  DEFAULT_MODEL, DEFAULT_PASS_BAR, KINDS, MAX_ROUNDS, RESPONSE_SCHEMA, buildPrompt, costUsd, parseReview,
  renderMarkdown, roundAllowed, samplingFps, slug, verdict, type Finding, type Kind, type TechCheck, type Usage,
} from '../lib/gemini-review.ts';
import { QC } from '../lib/freq-qc.ts';

const API = 'https://generativelanguage.googleapis.com';
const args = process.argv.slice(2);
const opt = (k: string) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : undefined; };
const flag = (k: string) => args.includes(k);
const die = (msg: string): never => { console.error(`gemini-review: ${msg}`); process.exit(2); };

const VALUE_OPTS = ['--kind', '--title', '--round', '--prev', '--out', '--model', '--pass-bar', '--fps'];
const file = args.find((a, i) => !a.startsWith('--') && !VALUE_OPTS.includes(args[i - 1]));
if (!file || !existsSync(file)) die(`no video file given or not found: ${file ?? '(none)'}`);
const kind = (opt('--kind') ?? 'reel') as Kind;
if (!KINDS.includes(kind)) die(`--kind must be one of ${KINDS.join(', ')}`);
const title = opt('--title') ?? basename(file!).replace(/\.[^.]+$/, '');
const round = Number(opt('--round') ?? 1);
if (!roundAllowed(round, flag('--force'))) die(`round ${round} is past the cap of ${MAX_ROUNDS}. Hand the remaining findings to the owner (or pass --force if the owner asked for another round).`);
const model = opt('--model') ?? process.env.GEMINI_REVIEW_MODEL ?? DEFAULT_MODEL;
const passBar = Number(opt('--pass-bar') ?? DEFAULT_PASS_BAR);
const outDir = opt('--out') ?? join('reviews', slug(title));
const prevPath = opt('--prev') ?? (round > 1 ? join(outDir, `round-${round - 1}.json`) : undefined);
const previous: Finding[] | undefined = prevPath && existsSync(prevPath) ? JSON.parse(readFileSync(prevPath, 'utf8')).review.findings : undefined;

// ---- machine checks (facts, measured here; Gemini is told the numbers, not asked to judge them) ----
function probe(path: string) {
  const j = JSON.parse(execFileSync('ffprobe', ['-v', 'error', '-show_streams', '-show_format', '-of', 'json', path], { encoding: 'utf8' }));
  const v = j.streams.find((s: { codec_type: string }) => s.codec_type === 'video');
  const a = j.streams.find((s: { codec_type: string }) => s.codec_type === 'audio');
  return { v, a, duration: Number(j.format.duration), formatKbps: Number(j.format.bit_rate) / 1000 };
}
function loudness(path: string): { lufs: number; tp: number } | null {
  const out = spawnSync('ffmpeg', ['-hide_banner', '-nostats', '-i', path, '-map', '0:a:0', '-af', 'ebur128=peak=true', '-f', 'null', '-'], { encoding: 'utf8', maxBuffer: 64 * 1024 * 1024 }).stderr ?? '';
  const summary = out.slice(out.lastIndexOf('Summary:'));
  const lufs = Number(/I:\s+(-?[\d.]+) LUFS/.exec(summary)?.[1]);
  const tp = Number(/Peak:\s+(-?[\d.]+|-inf) dBFS/.exec(summary)?.[1]);
  return Number.isFinite(lufs) ? { lufs, tp: Number.isFinite(tp) ? tp : -Infinity } : null;
}

const p = probe(file!);
if (!p.v) die('file has no video stream');
const tech: TechCheck[] = [];
const shortSide = Math.min(p.v.width, p.v.height);
tech.push({ name: 'resolution', ok: shortSide >= 1080, detail: `${p.v.width}×${p.v.height}` });
if (kind === 'reel' || kind === 'short') tech.push({ name: 'vertical', ok: p.v.height > p.v.width, detail: p.v.height > p.v.width ? '9:16' : 'not vertical' });
tech.push({ name: 'codec', ok: p.v.codec_name === 'h264', detail: p.v.codec_name });
const vKbps = Number(p.v.bit_rate) / 1000 || p.formatKbps;
tech.push({ name: 'video bitrate', ok: vKbps >= 10_000, detail: `${(vKbps / 1000).toFixed(1)} Mbps (hub standard 10 Mbps+)` });
if (!p.a) tech.push({ name: 'audio', ok: false, detail: 'no audio stream' });
else {
  const l = loudness(file!);
  if (!l) tech.push({ name: 'loudness', ok: false, detail: 'could not measure' });
  else {
    tech.push({ name: 'loudness', ok: Math.abs(l.lufs - QC.loudnessLufs) <= QC.loudnessTolLu, detail: `${l.lufs.toFixed(1)} LUFS (target ${QC.loudnessLufs} ±${QC.loudnessTolLu})` });
    tech.push({ name: 'true peak', ok: l.tp <= QC.maxTruePeakDbtp, detail: `${l.tp.toFixed(1)} dBTP (max ${QC.maxTruePeakDbtp})` });
  }
}

const fps = Number(opt('--fps') ?? samplingFps(kind, p.duration));
const prompt = buildPrompt({ kind, title, round, previous, tech, durationS: p.duration });
const bytes = readFileSync(file!);
const sha256 = createHash('sha256').update(bytes).digest('hex');

if (flag('--dry-run')) {
  console.log(prompt);
  console.log(`\n--- dry run: ${model}, ${fps} fps sampling, ${(bytes.length / 1e6).toFixed(1)} MB, round ${round}. Machine checks: ${tech.every((t) => t.ok) ? 'all pass' : tech.filter((t) => !t.ok).map((t) => t.name).join(', ') + ' FAIL'}`);
  process.exit(0);
}

const key = process.env.GEMINI_API_KEY;
if (!key) die('GEMINI_API_KEY is not set (put it in .env locally, or add it as a repo secret for the workflow). gemini-4-neon needs a paid-tier key.');

async function call(url: string, init: RequestInit, what: string): Promise<Response> {
  for (let attempt = 1; ; attempt++) {
    const r = await fetch(url, { ...init, headers: { 'x-goog-api-key': key!, ...(init.headers as Record<string, string>) } });
    if (r.ok) return r;
    const body = await r.text();
    if ((r.status === 429 || r.status >= 500) && attempt < 3) { await new Promise((s) => setTimeout(s, 5000 * attempt)); continue; }
    die(`${what} failed: HTTP ${r.status} ${body.slice(0, 400)}`);
  }
}

async function upload(): Promise<{ name: string; uri: string; mimeType: string }> {
  const start = await call(`${API}/upload/v1beta/files`, {
    method: 'POST',
    headers: {
      'X-Goog-Upload-Protocol': 'resumable', 'X-Goog-Upload-Command': 'start',
      'X-Goog-Upload-Header-Content-Length': String(bytes.length), 'X-Goog-Upload-Header-Content-Type': 'video/mp4',
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ file: { display_name: `${slug(title)}_r${round}` } }),
  }, 'upload start');
  const url = start.headers.get('x-goog-upload-url') ?? die('upload start returned no upload URL');
  const done = await call(url, {
    method: 'POST',
    headers: { 'Content-Length': String(bytes.length), 'X-Goog-Upload-Offset': '0', 'X-Goog-Upload-Command': 'upload, finalize' },
    body: bytes,
  }, 'upload');
  let f = (await done.json()).file;
  for (let i = 0; f.state !== 'ACTIVE'; i++) {
    if (f.state === 'FAILED') die(`Gemini could not process the video: ${JSON.stringify(f.error ?? {})}`);
    if (i > 120) die('video still processing after 10 minutes');
    await new Promise((s) => setTimeout(s, 5000));
    f = await (await call(`${API}/v1beta/${f.name}`, { method: 'GET' }, 'file status')).json();
  }
  return f;
}

async function review(f: { uri: string; mimeType: string }, withFps: boolean) {
  const videoPart: Record<string, unknown> = { file_data: { mime_type: f.mimeType, file_uri: f.uri } };
  if (withFps) videoPart.video_metadata = { fps };
  const body = {
    contents: [{ role: 'user', parts: [videoPart, { text: prompt }] }],
    generationConfig: { responseMimeType: 'application/json', responseSchema: RESPONSE_SCHEMA, temperature: 0.2 },
  };
  const r = await fetch(`${API}/v1beta/models/${model}:generateContent`, {
    method: 'POST', headers: { 'x-goog-api-key': key!, 'Content-Type': 'application/json' }, body: JSON.stringify(body),
  });
  return { status: r.status, json: await r.json().catch(() => ({})) as Record<string, unknown> };
}

const f = await upload();
let res = await review(f, true);
let sampledFps: number | 'default' = fps;
if (res.status === 400 && /video_metadata|fps/i.test(JSON.stringify(res.json))) { res = await review(f, false); sampledFps = 'default'; }
for (let attempt = 1; (res.status === 429 || res.status >= 500) && attempt < 3; attempt++) {
  await new Promise((s) => setTimeout(s, 8000 * attempt));
  res = await review(f, sampledFps !== 'default');
}
await fetch(`${API}/v1beta/${(f as { name: string }).name}`, { method: 'DELETE', headers: { 'x-goog-api-key': key } }).catch(() => undefined);
if (res.status !== 200) die(`review failed: HTTP ${res.status} ${JSON.stringify(res.json).slice(0, 400)}`);

const cand = (res.json.candidates as { content?: { parts?: { text?: string; thought?: boolean }[] }; finishReason?: string }[] | undefined)?.[0];
const text = cand?.content?.parts?.filter((x) => !x.thought).map((x) => x.text ?? '').join('') ?? '';
if (!text) die(`Gemini returned no review (finishReason ${cand?.finishReason ?? 'none'})`);
const rv = parseReview(text);
const usage = (res.json.usageMetadata ?? {}) as Usage;
const usd = costUsd(usage);
const v = verdict(rv, tech, round, passBar);

mkdirSync(outDir, { recursive: true });
const record = {
  title, kind, file: basename(file!), sha256, bytes: statSync(file!).size, durationS: p.duration, model, sampledFps, round,
  passBar, verdict: v, usd: Number(usd.toFixed(4)), usage, commit: (() => { try { return execFileSync('git', ['rev-parse', 'HEAD'], { encoding: 'utf8' }).trim(); } catch { return null; } })(),
  reviewedAt: new Date().toISOString(), tech, review: rv,
};
writeFileSync(join(outDir, `round-${round}.json`), JSON.stringify(record, null, 2) + '\n');
const md = renderMarkdown({ title, file: basename(file!), sha256, model, round, review: rv, tech, verdict: v, usd, passBar });
writeFileSync(join(outDir, `round-${round}.md`), md);
console.log(md);
console.log(`wrote ${join(outDir, `round-${round}.json`)} and .md`);
process.exit(v === 'PASS' ? 0 : 1);
