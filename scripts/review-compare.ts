/**
 * npm run review:compare                     every comparison in reviews/order-test/log.json: a real win, or a tie? (DIRECTION.md rule 45)
 * npm run review:compare -- other.json       the same for another log
 * npm run review:compare -- --prompt         the standard wording to paste
 */
import { readFileSync } from 'node:fs';
import { COMPARE_PROMPT, compareCuts, type Run } from '../lib/review-compare.js';

function report(file: string): void {
  const log = JSON.parse(readFileSync(file, 'utf8')) as { tests?: { id: string; runs: Run[] }[] };
  if (!Array.isArray(log.tests) || !log.tests.length) throw new Error('no "tests" in this log');
  for (const t of log.tests) {
    if (!Array.isArray(t.runs)) throw new Error(`"${t.id}" has no runs`);
    const v = compareCuts(t.runs);
    const marks = Object.entries(v.mean).map(([cut, m]) => `${cut} ${m}`).join(', ');
    console.log(`${t.id}: ${v.winner.toUpperCase()} (${v.reason})\n  average ${marks} | order changed nothing: ${v.stable ? 'yes' : 'no'} | second slot gained ${v.secondSlotBonus} | one file moved up to ${v.swing} | ${t.runs.length} runs`);
  }
}

const arg = process.argv[2];
if (arg === '--prompt') {
  console.log(COMPARE_PROMPT);
} else if (arg?.startsWith('-')) {
  console.error(`unknown option ${arg}. Use --prompt, or a log file.`);
  process.exitCode = 1;
} else {
  const file = arg ?? 'reviews/order-test/log.json';
  try {
    report(file);
  } catch (e) {
    console.error(`${file}: ${e instanceof Error ? e.message : String(e)}`);
    process.exitCode = 1;
  }
}
