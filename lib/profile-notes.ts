/** The Instagram profile note ("one liner"): which line belongs to which day. Rule: posts/SENDING.md. */
import { readFileSync } from 'node:fs';
import { join } from 'node:path';

export interface NotePlan { account: string; start: string; days_per_line: number; astra: string; lines: string[] }
/** The profile bubble shows three short lines; longer text is cut off. */
export const NOTE_MAX = 45;

export const loadNotes = (path = join(process.cwd(), 'posts', 'instagram', 'notes.json')): NotePlan =>
  JSON.parse(readFileSync(path, 'utf8')) as NotePlan;

/** Today's date in Houston, YYYY-MM-DD. */
export const centralDate = (now = new Date()): string =>
  new Intl.DateTimeFormat('en-CA', { timeZone: 'America/Chicago' }).format(now);

/** The line for a YYYY-MM-DD date, or undefined before the start or after the list runs out. */
export function noteFor(plan: NotePlan, date: string): { index: number; line: string; left: number } | undefined {
  const days = Math.round((Date.parse(`${date}T00:00:00Z`) - Date.parse(`${plan.start}T00:00:00Z`)) / 86_400_000);
  const index = Math.floor(days / plan.days_per_line);
  const line = plan.lines[index];
  return line === undefined ? undefined : { index, line, left: plan.lines.length - index - 1 };
}
