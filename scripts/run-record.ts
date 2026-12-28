/**
 * Run records: runs/<slug>.json. Edit the lists by hand; use this to start one, read one, and log outside actions.
 *
 *   npm run record -- new 038_TITLE --by Claude --goal "What this piece has to do"
 *   npm run record -- show 038_TITLE
 *   npm run record -- act 038_TITLE youtube:post submitted --by Claude     before you press the button
 *   npm run record -- act 038_TITLE youtube:post confirmed --by Claude --ref https://youtu.be/...
 *
 * submitted refuses (exit 1) if that action was already sent and never confirmed, so a timeout can't become a double post.
 */
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { SLUG, runProblems, setAction, type ActionState, type RunRecord } from '../lib/run-record.ts';

const args = process.argv.slice(2);
const opt = (k: string) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : undefined; };
const die = (m: string): never => { console.error(`record: ${m}`); process.exit(1); };
const [cmd, slug = ''] = args;
if (!['new', 'show', 'act'].includes(cmd) || !SLUG.test(slug)) die('use new, show or act, then a slug like 038_TITLE');
const path = `runs/${slug}.json`;
const by = () => opt('--by') ?? die('--by <which assistant> is required');
const save = (r: RunRecord) => {
  const p = runProblems(r, slug);
  if (p.length) die(p.join('; '));
  mkdirSync('runs', { recursive: true });
  writeFileSync(path, JSON.stringify(r, null, 2) + '\n');
};
const load = (): RunRecord => {
  if (!existsSync(path)) die(`${path} does not exist; start it with new`);
  const r = JSON.parse(readFileSync(path, 'utf8')) as RunRecord;
  const p = runProblems(r, slug);
  return p.length ? die(`${path}: ${p.join('; ')}`) : r;
};
const now = new Date().toISOString();

if (cmd === 'new') {
  if (existsSync(path)) die(`${path} already exists; read it with show`);
  save({ slug, goal: opt('--goal') ?? die('--goal is required'), phase: 'plan', updated: now, by: by(), confirmed: [], rejected: [], next: [], unverified: [], actions: [] });
  console.log(`started ${path}`);
} else if (cmd === 'show') {
  const r = load();
  const list = (name: string, xs: string[]) => console.log(`${name}:${xs.length ? '' : ' none'}${xs.map((x) => `\n  - ${x}`).join('')}`);
  console.log(`${r.slug} [${r.phase}] updated ${r.updated} by ${r.by}\nGoal: ${r.goal}`);
  list('Confirmed', r.confirmed.map((x) => `${x.fact} (${x.proof})`));
  list('Rejected, do not retry', r.rejected.map((x) => `${x.idea}: ${x.why}`));
  list('Unverified', r.unverified);
  list('Outside actions', r.actions.map((a) => `${a.key} ${a.state}${a.ref ? ` ${a.ref}` : ''} (${a.by}, ${a.at})`));
  list('Next', r.next);
} else {
  const [, , key = '', state = ''] = args;
  const r = load();
  try { save(setAction(r, key, state as ActionState, by(), now, opt('--ref'))); } catch (e) { die((e as Error).message); }
  console.log(`${key}: ${state}`);
}
