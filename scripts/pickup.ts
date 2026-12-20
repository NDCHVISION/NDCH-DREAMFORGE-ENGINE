/**
 * Pickup lane (DIRECTION.md rule 41, docs/PICKUP_LANE.md): fix one broken beat without
 * regenerating the reel. Spends nothing; generation goes through the routes `plan` prints.
 *
 *   npm run pickup -- plan   <cut.mp4> --in 3.2 --out 4.6 [--blend 4] [--id 043_eye_early]
 *   npm run pickup -- splice <cut.mp4> <pickup.mp4> --plan renders/pickups/<id>/plan.json
 *                            [--offset 0.3] [--speed 1.05] [--out <file>] [--preset slow]
 *
 * plan   writes renders/pickups/<id>/: first.png (the cut at in-B), last.png (the cut at out+B),
 *        plan.json (the window, the routes and their cost, a free-lane job to paste).
 * splice lays the pickup over the window, copies the cut's audio untouched, then checks length,
 *        audio and both joins, and writes check.json beside the result. Exit 1 if the check fails.
 */
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { basename, dirname, join } from 'node:path';
import { execFileSync } from 'node:child_process';
import {
  audioPackets,
  grabFrame,
  pickupCheckProblems,
  pickupLengthProblems,
  pickupRoutes,
  pickupSpliceArgs,
  probeVideo,
  resolvePickupWindow,
  stillSsim,
  type PickupWindow,
} from '../lib/pickup.ts';

function flag(args: string[], name: string): string | undefined {
  const i = args.indexOf(`--${name}`);
  return i >= 0 ? args[i + 1] : undefined;
}
function num(args: string[], name: string): number | undefined {
  const v = flag(args, name);
  if (v === undefined) return undefined;
  const n = Number(v);
  if (!Number.isFinite(n)) throw new Error(`--${name} must be a number`);
  return n;
}

interface PlanFile {
  cut: string;
  window: PickupWindow;
  width: number;
  height: number;
}

function plan(args: string[]): void {
  const cut = args[0];
  const inSecs = num(args, 'in');
  const outSecs = num(args, 'out');
  if (!cut || inSecs === undefined || outSecs === undefined) throw new Error('usage: pickup plan <cut.mp4> --in <s> --out <s> [--blend frames] [--id name]');
  const info = probeVideo(cut);
  const w = resolvePickupWindow({ inSecs, outSecs, fps: info.fps, durationSecs: info.durationSecs, blendFrames: num(args, 'blend') });
  const id = flag(args, 'id') ?? `${basename(cut).replace(/\.[^.]+$/, '')}_${String(w.inSecs).replace('.', 'p')}`;
  const dir = join('renders', 'pickups', id);
  mkdirSync(dir, { recursive: true });
  grabFrame(cut, w.startSecs, join(dir, 'first.png'));
  grabFrame(cut, w.endSecs, join(dir, 'last.png'));
  const routes = pickupRoutes(w);
  const wan = routes.find((r) => r.id === 'free-wan')!;
  const body = {
    cut,
    window: w,
    width: info.width,
    height: info.height,
    routes,
    prompt_to_write:
      'Describe only what must happen between first.png and last.png, in the cut\'s own look (rule 4: name the light, give the move a shape). Show the owner the exact prompt before any paid route.',
    free_gen_job: {
      name: `pickup_${id}`,
      engine: 'video-wan',
      takes: 2,
      image: join(dir, 'first.png'),
      seconds: wan.generateSecs,
      prompt: '<the pickup prompt>',
    },
  };
  writeFileSync(join(dir, 'plan.json'), JSON.stringify(body, null, 2) + '\n');
  console.log(`pickup window ${w.inSecs}-${w.outSecs} s, blend ${w.blendFrames} frames: make ${w.neededSecs} s starting on first.png`);
  console.log(`wrote ${dir}/first.png, last.png, plan.json`);
  for (const r of routes) console.log(`  ${r.id.padEnd(17)} ${r.cost}${r.pinsLastFrame ? ' (pins last frame)' : ''}`);
  if (!info.hasAudio) console.log('note: the cut has no audio stream');
}

function splice(args: string[]): void {
  const [cut, pickup] = args;
  const planPath = flag(args, 'plan');
  if (!cut || !pickup || !planPath) throw new Error('usage: pickup splice <cut.mp4> <pickup.mp4> --plan <plan.json> [--offset s] [--speed x] [--out file]');
  const p = JSON.parse(readFileSync(planPath, 'utf8')) as PlanFile;
  const w = p.window;
  const offset = num(args, 'offset') ?? 0;
  const speed = num(args, 'speed') ?? 1;
  const made = probeVideo(pickup);
  const short = pickupLengthProblems(w, made.durationSecs, { pickupOffsetSecs: offset, speed });
  if (short.length) throw new Error(short.join('\n'));
  const out = flag(args, 'out') ?? join(dirname(planPath), `${basename(cut).replace(/\.[^.]+$/, '')}_pickup.mp4`);
  execFileSync('ffmpeg', pickupSpliceArgs(cut, pickup, out, w, { width: p.width, height: p.height, pickupOffsetSecs: offset, speed, preset: flag(args, 'preset') }), { stdio: 'inherit' });

  // Check: the joins are measured on the pickup itself against the cut's own frames.
  const dir = dirname(out);
  const pStart = join(dir, 'check_pickup_first.png');
  const pEnd = join(dir, 'check_pickup_last.png');
  const cStart = join(dir, 'check_cut_first.png');
  const cEnd = join(dir, 'check_cut_last.png');
  grabFrame(pickup, offset, pStart);
  grabFrame(pickup, offset + (w.neededSecs - 1 / w.fps) * speed, pEnd);
  grabFrame(cut, w.startSecs, cStart);
  grabFrame(cut, w.endSecs, cEnd);
  const result = probeVideo(out);
  const metrics = {
    cutSecs: probeVideo(cut).durationSecs,
    outSecs: result.durationSecs,
    fps: w.fps,
    cutAudioPackets: audioPackets(cut),
    outAudioPackets: audioPackets(out),
    startJoinSsim: stillSsim(cStart, pStart),
    endJoinSsim: stillSsim(cEnd, pEnd),
  };
  const problems = pickupCheckProblems(metrics);
  writeFileSync(join(dir, 'check.json'), JSON.stringify({ out, metrics, problems }, null, 2) + '\n');
  console.log(`spliced ${out}`);
  console.log(`  length ${metrics.outSecs.toFixed(3)} s (cut ${metrics.cutSecs.toFixed(3)} s), audio packets ${metrics.outAudioPackets}/${metrics.cutAudioPackets}`);
  console.log(`  joins: start SSIM ${metrics.startJoinSsim.toFixed(3)}, end SSIM ${metrics.endJoinSsim.toFixed(3)}`);
  if (problems.length) {
    for (const x of problems) console.error(`FAIL ${x}`);
    process.exit(1);
  }
  console.log('PASS. Next: watch the joins at full speed, then the release gate and gemini-review on the whole reel (rules 36, 37).');
}

try {
  const [cmd, ...rest] = process.argv.slice(2);
  if (cmd === 'plan') plan(rest);
  else if (cmd === 'splice') splice(rest);
  else throw new Error('usage: pickup plan|splice ... (see the header of scripts/pickup.ts)');
} catch (e) {
  console.error(e instanceof Error ? e.message : e);
  process.exit(1);
}
