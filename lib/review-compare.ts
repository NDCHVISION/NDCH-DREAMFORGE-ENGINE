/**
 * Comparing two cuts with an AI reviewer (DIRECTION.md rule 45).
 *
 * On 2026-12-30 Gemini Neon, asked with one wording, changed its winner when the same two files were swapped. Asked with
 * the standard wording below it gave the same winner, and the same marks, both ways round; so did ChatGPT Astra. So one
 * side-by-side is not evidence: a win needs both orders, the standard wording, and every run agreeing.
 */

/** One side-by-side. `first` and `second` name the cuts in the order they were attached; scores are the overall marks. */
export interface Run { reviewer: string; date: string; first: string; second: string; firstScore: number; secondScore: number; note?: string }

export interface Verdict {
  /** The cut that is better, 'tie', or 'not proven' when only one order was run. */
  winner: string;
  /** Average mark per cut, each order counting once however many times it was run. */
  mean: Record<string, number>;
  /** Points the second slot gained on average. Near 0 is healthy. */
  secondSlotBonus: number;
  /** Largest spread of marks for one identical file. */
  swing: number;
  /** Did the winner stay the same when the order changed? This is what the stability re-test watches. */
  stable: boolean;
  reason: string;
}

/** An average lead under this is a tie even when every run agrees. The tiny allowance in the check is for float error only. */
export const MIN_GAP = 0.3;

/** The standard wording. It makes the reviewer prove it watched and listened, and lets it call a tie. */
export const COMPARE_PROMPT = `Two cuts of the same video are attached: clip_1.mp4 first, clip_2.mp4 second. They are small preview copies, so ignore compression. I am not telling you which is newer. Watch the whole of both and listen to both audio tracks. First line: say whether you processed the audio, and how many frames per second you sampled from each. Judge both strictly, on one scale, against the best work posted today. For each cut give 0 to 10: hook, craft, motion, sound, emotional force, replay, overall. Then say which cut is better overall and by how many points, or say it is a tie. For each main part of the video name the better cut and why, in one line with a timestamp. If two parts are identical, say so. Then list anything the better cut does worse than the other. Under 300 words.`;

const avg = (n: number[]) => n.reduce((a, b) => a + b, 0) / n.length;
const r2 = (n: number) => Math.round(n * 100) / 100;

export function compareCuts(runs: Run[]): Verdict {
  if (!runs.length) throw new Error('no runs to compare');
  for (const r of runs) {
    for (const k of ['reviewer', 'first', 'second'] as const) if (typeof r[k] !== 'string' || !r[k].trim()) throw new Error(`a run has no ${k}`);
  }
  const cuts = [...new Set(runs.flatMap((r) => [r.first, r.second]))].sort();
  if (cuts.length !== 2) throw new Error(`a comparison is between exactly two cuts, got ${cuts.length}: ${cuts.join(', ')}`);
  if (runs.some((r) => r.first === r.second)) throw new Error('a run compares a cut with itself');
  if (new Set(runs.map((r) => r.reviewer)).size > 1) throw new Error('compare one reviewer at a time: two reviewers do not share a scale');
  for (const r of runs) {
    for (const s of [r.firstScore, r.secondScore]) if (!Number.isFinite(s) || s < 0 || s > 10) throw new Error(`score out of range: ${s}`);
  }
  const [a, b] = cuts;
  const markOf = (r: Run, c: string) => (r.first === c ? r.firstScore : r.secondScore);
  const orders = [runs.filter((r) => r.first === a), runs.filter((r) => r.first === b)].filter((o) => o.length > 0);
  const swing = r2(Math.max(...cuts.map((c) => { const m = runs.map((r) => markOf(r, c)); return Math.max(...m) - Math.min(...m); })));
  const meanOf = (c: string) => avg(orders.map((o) => avg(o.map((r) => markOf(r, c)))));
  const mean = { [a]: r2(meanOf(a)), [b]: r2(meanOf(b)) };
  const secondSlotBonus = r2(avg(orders.map((o) => avg(o.map((r) => r.secondScore - r.firstScore)))));
  const leads = runs.map((r) => Math.sign(r2(markOf(r, a) - markOf(r, b))));
  const agree = leads[0] !== 0 && leads.every((l) => l === leads[0]);
  const both = orders.length === 2;
  const base = { mean, secondSlotBonus, swing, stable: both && (agree || leads.every((l) => l === 0)) };
  if (!both) return { ...base, winner: 'not proven', reason: 'only one order was run; swap the files and run it again' };
  const lead = Math.abs(meanOf(a) - meanOf(b));
  const gap = r2(lead);
  if (!agree) return { ...base, winner: 'tie', reason: 'the runs do not all agree on a winner' };
  if (lead < MIN_GAP - 1e-9) return { ...base, winner: 'tie', reason: `every run agrees, but a lead of ${gap} is under ${MIN_GAP}` };
  return { ...base, winner: leads[0] > 0 ? a : b, reason: `ahead by ${gap}, every run, both orders` };
}
