/**
 * Rule 42: get Gemini's review of a reel's plan before any clip is made. Method: docs/PLAN_REVIEW.md.
 *
 *   npm run review:plan -- <seed.json> --stage concept [--round 2 --prev reviews/<SLUG>/plan-concept-round-1.md]
 *   npm run review:plan -- <seed.json> --stage board   [--stills <dir>] [--audio voice.mp3]
 *
 * Prints the prompt to paste into the Gemini app (Neon). No API key, no cost. The board stage also writes
 * output/<reel_id>_animatic.mp4 (each still held for its planned time) to attach with the prompt.
 */
import { execFileSync } from 'node:child_process';
import { existsSync, mkdirSync, readFileSync, readdirSync } from 'node:fs';
import { join } from 'node:path';
import { PREFLIGHT_MAX_ROUNDS, STAGES, buildPlanPrompt, planSha256, viewerProblems, type Stage } from '../lib/gemini-preflight.ts';

const args = process.argv.slice(2);
const opt = (k: string) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : undefined; };
const die = (m: string): never => { console.error(`review:plan: ${m}`); process.exit(2); };

const path = args[0];
if (!path || path.startsWith('--') || !existsSync(path)) die('give a seed or draft JSON first');
const stage = (opt('--stage') ?? 'concept') as Stage;
if (!STAGES.includes(stage)) die(`--stage must be ${STAGES.join(' or ')}`);
const round = Number(opt('--round') ?? 1);
if (!Number.isInteger(round) || round < 1 || round > PREFLIGHT_MAX_ROUNDS) die(`round must be 1 to ${PREFLIGHT_MAX_ROUNDS}; after that the owner decides`);
const prev = opt('--prev');
if (prev && !existsSync(prev)) die(`previous report not found: ${prev}`);
const seed = JSON.parse(readFileSync(path!, 'utf8'));

const missing = viewerProblems(seed);
if (missing.length) die(missing.join('; '));

if (stage === 'board') {
  const n = /^NDCH_(\d+)/.exec(seed.reel_id)?.[1] ?? die('seed has no reel_id');
  const dir = opt('--stills') ?? 'reels/express/stills/approved';
  const files = existsSync(dir) ? readdirSync(dir) : [];
  const b: number[] = seed.section_boundaries ?? [0, 5, 15, 25, 37, 45];
  const stills = b.slice(1).map((_, i) => {
    const f = files.find((x) => new RegExp(`^NDCH_${n}_clip0?${i + 1}\\.(png|jpe?g|webp)$`, 'i').test(x));
    return f ? join(dir, f) : die(`no still for shot ${i + 1} (NDCH_${n}_clip0${i + 1}.*) in ${dir}`);
  });
  mkdirSync('output', { recursive: true });
  const out = `output/${seed.reel_id}_animatic.mp4`;
  const audio = opt('--audio');
  if (audio && !existsSync(audio)) die(`audio not found: ${audio}`);
  const inputs = stills.flatMap((s, i) => ['-loop', '1', '-framerate', '24', '-t', String(b[i + 1] - b[i]), '-i', s]);
  const fit = stills.map((_, i) => `[${i}:v]scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,setsar=1,format=yuv420p[v${i}]`);
  execFileSync('ffmpeg', ['-v', 'error', '-y', ...inputs, ...(audio ? ['-i', audio] : []),
    '-filter_complex', `${fit.join(';')};${stills.map((_, i) => `[v${i}]`).join('')}concat=n=${stills.length}:v=1:a=0[v]`,
    '-map', '[v]', ...(audio ? ['-map', `${stills.length}:a`, '-c:a', 'aac', '-shortest'] : []), '-c:v', 'libx264', '-crf', '24', out]);
  console.error(`animatic: ${out} (attach it in Gemini with the prompt below)`);
}
console.log(buildPlanPrompt(seed, stage, round, prev ? readFileSync(prev, 'utf8') : ''));
console.error(`plan_sha256 for the ${stage} entry in gemini_preflight: ${planSha256(seed)}`);
