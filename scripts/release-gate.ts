/**
 * Release gate (DIRECTION.md rule 37): hook text on frame one, no dead air, no long holds, no stalls,
 * and on-screen captions that follow the copy rules (lib/copy-lint.ts: no em dashes, no invisible characters).
 *
 *   tsx scripts/release-gate.ts <video.mp4> --srt <captions.srt> [--spec <render spec.json>] [--reel-id NDCH_042_X] [--words <words.json>]
 *                               [--out <report.json>] [--strict]
 *
 * --srt     the reel's captions in the final timeline (generate-reel writes /tmp/reel-subtitles-*.srt;
 *           the Express workflow also releases it as <ID>_captions.srt).
 * --words   the spoken word timings in the final timeline ([{word,startSeconds,endSeconds}]; generate-reel writes
 *           /tmp/reel-subtitles-*.words.json next to the .srt). Without it the caption-sync check is skipped.
 * --spec    reads reel_id and `release_gate_waiver` ({ "<check>": "<reason>" }) from the render spec.
 * --strict  exit 1 when a check fails on a reel from RELEASE_GATE_FROM on. The Express workflow runs
 *           with it before the upload, so a failing reel is not released. Earlier reels only report.
 *
 *   tsx scripts/release-gate.ts <video.mp4> --verify <report.json>
 *           Before posting: is this the exact file the gate checked, and did it pass? Exits 1 if not.
 */
import { createHash } from 'node:crypto';
import { createReadStream, readFileSync, writeFileSync } from 'node:fs';
import {
  RELEASE_GATE_FROM, captionCopyCheck, gateApplies, holdCheck, hookTextCheck, measureCompositions, measureMotion, parseSrt,
  captionSyncCheck, resolveWaivers, stallCheck, verdict, verifyReport, voiceGapCheck,
} from '../lib/release-gate.ts';

const args = process.argv.slice(2);
const opt = (k: string) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : undefined; };
const VALUE_OPTS = ['--srt', '--spec', '--reel-id', '--out', '--words', '--verify'];
const video = args.find((a, i) => !a.startsWith('--') && !VALUE_OPTS.includes(args[i - 1]));
const srtPath = opt('--srt');
const fileSha = async (path: string) => { const h = createHash('sha256'); for await (const c of createReadStream(path)) h.update(c); return h.digest('hex'); };
if (video && args.includes('--verify')) {
  const report = opt('--verify');
  if (!report) { console.error('release gate: --verify needs the report JSON'); process.exit(2); }
  const problems = verifyReport(JSON.parse(readFileSync(report, 'utf8')), await fileSha(video));
  console.log(problems.length ? `NOT CLEARED TO POST: ${problems.join('; ')}` : 'Cleared: this is the file the release gate passed.');
  process.exit(problems.length ? 1 : 0);
}
if (!video || !srtPath) {
  console.error('Usage: tsx scripts/release-gate.ts <video.mp4> --srt <captions.srt> [--spec <spec.json>] [--reel-id <id>] [--out <report.json>] [--strict]');
  process.exit(2);
}
const spec = opt('--spec') ? JSON.parse(readFileSync(opt('--spec')!, 'utf8')) : {};
const reelId: string = opt('--reel-id') ?? spec.reel_id ?? '';
const waivers = resolveWaivers(spec.release_gate_waiver, `${reelId || 'spec'}.release_gate_waiver`);
const applies = gateApplies(reelId);

const cues = parseSrt(readFileSync(srtPath, 'utf8'));
const lastLine = cues.length ? cues[cues.length - 1].end : Infinity;
const results = [
  hookTextCheck(cues),
  voiceGapCheck(cues),
  captionCopyCheck(cues),
  captionSyncCheck(cues, opt('--words') ? JSON.parse(readFileSync(opt('--words')!, 'utf8')) : undefined),
  holdCheck(measureCompositions(video), lastLine),
  stallCheck(measureMotion(video), lastLine),
];
const v = verdict(results, waivers, applies);

console.log(`Release gate (rule 37) for ${reelId || video}: ${v.status.toUpperCase()}${applies ? '' : ` (reels before ${String(RELEASE_GATE_FROM).padStart(3, '0')} are reported, not blocked)`}`);
for (const r of v.results) {
  console.log(`  ${r.ok ? '✓' : r.waived ? '~' : '✗'} ${r.check}: ${r.detail}${r.waived ? ` (waived: ${r.waived})` : ''}`);
  for (const p of r.problems) console.log(`      - ${p}`);
}
const out = opt('--out');
if (out) writeFileSync(out, JSON.stringify({ reelId, video, sha256: await fileSha(video), status: v.status, results: v.results, checkedAt: new Date().toISOString() }, null, 2) + '\n');
process.exit(args.includes('--strict') && v.status === 'fail' ? 1 : 0);
