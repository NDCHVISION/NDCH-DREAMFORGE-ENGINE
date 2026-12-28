/**
 * Run records (AGENTS.md section 2): one JSON per piece in runs/, so any assistant can pick up where another stopped.
 * It holds what is confirmed, what was tried and rejected, what is next, and every action taken outside the repo.
 * This repo is public: no keys, no B line, nothing about the owner's medical identity.
 */
export const PHASES = ['plan', 'stills', 'clips', 'edit', 'review', 'ready', 'scheduled', 'posted', 'blocked', 'dropped'] as const;
/** planned: not sent. submitted: sent, no answer yet. unknown: it failed or timed out and may have gone through. confirmed: seen on the platform. absent: looked, and it is not there. */
export const ACTION_STATES = ['planned', 'submitted', 'unknown', 'confirmed', 'absent'] as const;
export type ActionState = (typeof ACTION_STATES)[number];

export interface OutsideAction { key: string; state: ActionState; ref?: string; by: string; at: string }
export interface RunRecord {
  slug: string;
  goal: string;
  phase: (typeof PHASES)[number];
  updated: string;
  by: string;
  confirmed: { fact: string; proof: string }[];
  rejected: { idea: string; why: string }[];
  next: string[];
  unverified: string[];
  actions: OutsideAction[];
}

export const SLUG = /^[A-Za-z0-9][\w-]*$/;
export const ACTION_KEY = /^[a-z0-9-]+:[a-z0-9-]+$/;
const text = (v: unknown): v is string => typeof v === 'string' && v.trim() !== '';
const day = (v: unknown) => typeof v === 'string' && /^\d{4}-\d{2}-\d{2}/.test(v) && !Number.isNaN(Date.parse(v));

export function runProblems(r: Partial<RunRecord>, fileSlug: string): string[] {
  const out: string[] = [];
  if (r.slug !== fileSlug) out.push(`slug must match the file name (${fileSlug})`);
  for (const k of ['goal', 'by'] as const) if (!text(r[k])) out.push(`${k} is missing`);
  if (!day(r.updated)) out.push('updated must be a date');
  if (!PHASES.includes(r.phase as never)) out.push(`phase must be one of ${PHASES.join(', ')}`);
  const list = <T>(k: keyof RunRecord, ok: (x: T) => boolean, want: string) => {
    const v = r[k];
    if (!Array.isArray(v)) out.push(`${k} must be a list`);
    else (v as T[]).forEach((x, i) => { if (!ok(x)) out.push(`${k}[${i}] needs ${want}`); });
  };
  list<RunRecord['confirmed'][number]>('confirmed', (x) => text(x?.fact) && text(x?.proof), 'a fact and its proof');
  list<RunRecord['rejected'][number]>('rejected', (x) => text(x?.idea) && text(x?.why), 'an idea and why it was rejected');
  list<string>('next', text, 'text');
  list<string>('unverified', text, 'text');
  list<OutsideAction>('actions', (a) => ACTION_KEY.test(a?.key ?? '') && ACTION_STATES.includes(a.state) && text(a.by) && day(a.at) && (a.state !== 'confirmed' || text(a.ref)),
    'a key like youtube:post, a known state, by and at, plus a ref once confirmed');
  if (Array.isArray(r.actions) && new Set(r.actions.map((a) => a?.key)).size !== r.actions.length) out.push('each action key appears once; update its state');
  return out;
}

/** Why this action may not be sent now. Null means go. */
export function sendBlock(a: OutsideAction | undefined): string | null {
  switch (a?.state) {
    case 'confirmed': return `already done (${a.ref})`;
    case 'submitted':
    case 'unknown': return `sent on ${a.at} by ${a.by} and never confirmed. Look on the platform first, then record confirmed (with the link) or absent`;
    default: return null;
  }
}

export function setAction(r: RunRecord, key: string, state: ActionState, by: string, at: string, ref?: string): RunRecord {
  if (!ACTION_KEY.test(key)) throw new Error('action key must look like youtube:post');
  if (!ACTION_STATES.includes(state)) throw new Error(`state must be one of ${ACTION_STATES.join(', ')}`);
  if (state === 'confirmed' && !text(ref)) throw new Error('confirmed needs a ref (the live link or id)');
  const old = r.actions.find((a) => a.key === key);
  if (state === 'submitted' || state === 'planned') {
    const why = sendBlock(old);
    if (why) throw new Error(`${key}: ${why}`);
  }
  const action: OutsideAction = { key, state, ...(ref ? { ref } : {}), by, at };
  return { ...r, by, updated: at, actions: old ? r.actions.map((a) => (a === old ? action : a)) : [...r.actions, action] };
}
