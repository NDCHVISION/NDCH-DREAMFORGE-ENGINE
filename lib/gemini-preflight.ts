import { storyCraftNotes, type StoryCraft } from './story-shapes.ts';

/**
 * Rule 42 (DIRECTION.md): Gemini sees the plan before anything is built.
 *
 * Owner asked 2026-12-22, after 034, 035 and 037 scored 7.0, 7.5 and 7.5 as finished files. Story scored
 * 8.5 to 9 on all three; what cost them was picture and pace, which are fixed once the clips exist.
 * So a reel is reviewed twice before any clip is paid for or made:
 *   concept: the written plan (hook, shots, timing, story). Costs nothing to change.
 *   board:   the approved stills in order, timed as an animatic. Shows the frames and the holds.
 * The finished file still goes through rules 36 and 37. A 9 on the plan is not a 9 on the reel.
 */

import { createHash } from 'node:crypto';

/** From engine 044 (posted 038), the first reel with no clips made when this rule landed. */
export const PREFLIGHT_FROM = 44;
export const PREFLIGHT_PASS_BAR = 9;
export const PREFLIGHT_MAX_ROUNDS = 3;
export const STAGES = ['concept', 'board'] as const;
export type Stage = (typeof STAGES)[number];

export interface PreflightEntry { score: number; round: number; report: string; open_blockers: number; plan_sha256: string; changed_since?: string }

const SEGMENTS = ['hook', 'build', 'pivot', 'resolution', 'mobius_close'] as const;

interface PlanSeed extends StoryCraft {
  reel_id: string;
  posting_number?: string | null;
  episode_name?: string;
  title_hook?: string;
  concept?: string;
  theme?: string;
  character?: string;
  story_shape?: unknown;
  segments?: Record<string, { text: string; visual: string }>;
  section_boundaries?: readonly number[];
  clip_transitions?: { after_clip: number; type: string; note?: string }[];
  directing?: { signature?: string; because?: string; moments?: { on?: string; what?: string }[] };
  viewer?: { feel?: unknown; want?: unknown; stake?: unknown };
  gemini_preflight?: unknown;
  gemini_preflight_waiver?: unknown;
}

export function preflightApplies(reelId: string): boolean {
  const m = reelId.match(/^NDCH_(\d+)/);
  return m !== null && Number(m[1]) >= PREFLIGHT_FROM;
}

const canonical = (v: unknown): unknown => Array.isArray(v) ? v.map(canonical)
  : v && typeof v === 'object' ? Object.fromEntries(Object.entries(v).sort(([a], [b]) => (a < b ? -1 : a > b ? 1 : 0)).map(([k, x]) => [k, canonical(x)])) : v;

/** Fingerprint of what the reviewer judges, so a pass belongs to one version of the plan. Key order and render settings don't count. */
export function planSha256(seed: PlanSeed): string {
  const { concept, theme, character, story_shape, segments, section_boundaries, clip_transitions, directing, viewer, obstacle, turn_moment, viewer_knows_first } = seed;
  return createHash('sha256').update(JSON.stringify(canonical({ concept, theme, character, story_shape, segments, section_boundaries, clip_transitions, directing, viewer, obstacle, turn_moment, viewer_knows_first }))).digest('hex');
}

const VIEWER_ASK = {
  feel: 'the one thing a stranger should feel',
  want: 'what the figure on screen wants',
  stake: 'what they lose if they fail',
} as const;

/** The feeling, the want and the stake, written before the prompts (rule 42). */
export function viewerProblems(seed: PlanSeed): string[] {
  if (!preflightApplies(seed.reel_id)) return [];
  return (Object.keys(VIEWER_ASK) as (keyof typeof VIEWER_ASK)[]).flatMap((k) => {
    const v = seed.viewer?.[k];
    return typeof v === 'string' && v.trim() ? [] : [`viewer.${k} is missing: ${VIEWER_ASK[k]}`];
  });
}

const isReason = (v: unknown) => typeof v === 'string' && v.trim().split(/\s+/).length >= 6;

/** Problems that stop the build. `reportExists` is passed in so this stays pure. */
export function preflightProblems(seed: PlanSeed, reportExists: (path: string) => boolean): string[] {
  if (!preflightApplies(seed.reel_id)) return [];
  const w = seed.gemini_preflight_waiver;
  if (w !== undefined) {
    return isReason(w)
      ? []
      : ['gemini_preflight_waiver must be a sentence saying why the owner let this reel skip the plan review'];
  }
  const now = planSha256(seed);
  const all = (seed.gemini_preflight ?? {}) as Partial<Record<Stage, Partial<PreflightEntry>>>;
  return STAGES.flatMap((stage) => {
    const e = all[stage];
    if (!e || typeof e !== 'object') return [`gemini_preflight.${stage} is missing: run npm run review:plan -- <seed> --stage ${stage} before making clips`];
    const out: string[] = [];
    if (typeof e.score !== 'number' || e.score < PREFLIGHT_PASS_BAR || e.score > 10) out.push(`gemini_preflight.${stage}.score is ${e.score ?? 'missing'} (needs ${PREFLIGHT_PASS_BAR} to 10)`);
    if (e.open_blockers !== 0) out.push(`gemini_preflight.${stage}.open_blockers must be 0`);
    if (!Number.isInteger(e.round) || e.round! < 1 || e.round! > PREFLIGHT_MAX_ROUNDS) out.push(`gemini_preflight.${stage}.round must be 1 to ${PREFLIGHT_MAX_ROUNDS}`);
    if (typeof e.report !== 'string' || !/^reviews\/[\w./-]+\.md$/.test(e.report) || e.report.includes('..')) out.push(`gemini_preflight.${stage}.report must be a reviews/.../*.md path`);
    else if (!reportExists(e.report)) out.push(`gemini_preflight.${stage}.report not found: ${e.report}`);
    if (typeof e.plan_sha256 !== 'string' || !/^[0-9a-f]{64}$/.test(e.plan_sha256)) out.push(`gemini_preflight.${stage}.plan_sha256 is missing: copy it from the review:plan output`);
    else if (e.plan_sha256 !== now && !isReason(e.changed_since)) out.push(`gemini_preflight.${stage} passed a different version of this plan (${e.plan_sha256.slice(0, 12)}, now ${now.slice(0, 12)}): review it again, or say what changed and why it is safe in changed_since`);
    return out;
  });
}

function shotList(seed: PlanSeed): string {
  const b = seed.section_boundaries ?? [0, 5, 15, 25, 37, 45];
  return SEGMENTS.map((id, i) => {
    const s = seed.segments?.[id];
    const t = seed.clip_transitions?.find((x) => x.after_clip === i + 1);
    return `SHOT ${i + 1} (${b[i]}-${b[i + 1]} s, ${b[i + 1] - b[i]} s)\n  Voice: "${s?.text ?? ''}"\n  Picture: ${s?.visual ?? ''}${t ? `\n  Into the next shot: ${t.type}${t.note ? ` (${t.note})` : ''}` : ''}`;
  }).join('\n') + storyCraftNotes(seed);
}

const HOUSE = `Fixed by the brand, do not argue with these: dark, gritty, motivational, never bright or cheery; people move with purpose, never dance or pose softly; diverse casting; no promises, emoji or em dashes; it opens on its strongest image already moving; the last line runs back into the first; it ends on a title card.`;

export function buildPlanPrompt(seed: PlanSeed, stage: Stage, round = 1, previous = ''): string {
  const name = `${seed.posting_number ?? ''} ${seed.episode_name ?? seed.reel_id}`.trim();
  const prev = round > 1 && previous.trim() ? `\nThis is round ${round}. Your last notes are below. Say which are fixed before anything new.\n---\n${previous.trim()}\n---\n` : '';
  const what = stage === 'concept'
    ? 'Nothing has been made yet. You are reading the written plan, so every change is still free.'
    : 'You are watching an animatic: the approved still for each shot, held for its planned time. No clips exist yet. Judge the frames, the order and the timing. Do not mark it down for being still.';
  const ask = [
    'HOOK: would a stranger stop in the first 1.5 seconds on this exact first frame and line? If not, give two stronger openings built from this same idea.',
    'GUESS TEST: from the opening line and first frame alone, before reading on, what would a stranger guess this is about? Say whether that is too vague (no guess), right (half a guess) or gives it away (certain), and fix it if it is not half.',
    'PACE: go shot by shot. Nothing may hold one composition over 4 seconds. For each shot that would, say what to cut to, on which spoken word.',
    'PICTURE RISK: which shots will AI video most likely break (hands, faces changing between shots, water, crowds, morphing objects, physics)? Give a safer way to film each.',
    'CONTINUITY: anything about the person, clothes, place or light that could change from shot to shot, and the exact detail to lock.',
    'STORY: does someone who has never seen the series get it with the sound off? Is each line shown, not only said? Name the weakest line and rewrite it.',
    'FEELING: does the plan earn the feeling it names, or only state it? Name the shot where it lands, or say it never does.',
    'ENDING: does it land, and does it run back into the opening?',
    'SCORES out of 10: hook, pace, picture, story, ending, overall. Overall is what this would score as a finished reel against top accounts if it is made exactly as planned.',
    'WHAT MAKES IT A 9: the shortest list of changes that gets it there, most important first. Mark each BLOCKER or MINOR.',
    'VERDICT: BUILD IT or CHANGE FIRST.',
  ];
  return `Act as a strict short-form film director and editor. Review the plan for "${name}", a ${seed.section_boundaries?.at(-1) ?? 45} second vertical reel for Instagram, TikTok and YouTube Shorts. ${what} Be honest and specific; do not flatter. A low score now is useful, a low score after it is made is not.
${prev}
${HOUSE}

IDEA: ${seed.concept ?? ''}
WHAT IT SAYS: ${seed.theme ?? ''}
PERSON ON SCREEN: ${seed.character ?? 'none'}${seed.viewer ? `\nA STRANGER SHOULD FEEL: ${seed.viewer.feel ?? ''}\nWHAT THE FIGURE WANTS: ${seed.viewer.want ?? ''}\nWHAT THEY LOSE IF THEY FAIL: ${seed.viewer.stake ?? ''}` : ''}${typeof seed.story_shape === 'string' ? `\nSTORY SHAPE: ${seed.story_shape}` : ''}${seed.directing?.signature ? `\nDIRECTING IDEA: ${seed.directing.signature}, because ${seed.directing.because}. It lands on: ${(seed.directing.moments ?? []).map((m) => `"${m.on}" (${m.what})`).join('; ')}. Say if this idea fits the script, and name a stronger one if there is one.` : ''}

${shotList(seed)}

Answer in this order:
${ask.map((a, i) => `${i + 1}. ${a}`).join('\n')}`;
}
