/**
 * Gemini review: a second model watches and listens to a finished render and grades it against the
 * NDCH house standard, with timestamped findings. Claude (or the owner) fixes what is real, re-renders,
 * and runs the next round. Pure functions here; the API calls and ffmpeg live in scripts/gemini-review.ts.
 *
 * Why Gemini: it takes video and audio together as input, which Claude cannot. It does not replace the
 * machine gates (freq:qc, realms:qc, v2:qc, motion_profile.py, CIRCUIT_QUALITY.md); it covers what they
 * cannot measure: does the edit read, does it flow, does anything look or sound wrong.
 */

export type Kind = 'reel' | 'short' | 'freq' | 'realms' | 'long';
export const KINDS: Kind[] = ['reel', 'short', 'freq', 'realms', 'long'];
export type Severity = 'blocker' | 'major' | 'minor';
export const AREAS = ['hook', 'rhythm', 'transitions', 'captions', 'framing', 'presence', 'artifacts', 'audio', 'ending', 'loop', 'story'] as const;
export type Area = (typeof AREAS)[number];

export interface Finding { start: string; end: string; area: Area; severity: Severity; issue: string; fix: string }
/** One change on the way to the pass bar (DIRECTION.md rule 45). */
export interface PathStep { change: string; gain: number; effort: PathEffort }
export const PATH_EFFORTS = ['edit or grade', 're-render one shot', 'new animation or footage'] as const;
export type PathEffort = (typeof PATH_EFFORTS)[number];
export interface Followup { issue: string; resolved: boolean; note: string }
export interface Review {
  score: number;
  summary: string;
  hook: { verdict: 'stops the scroll' | 'weak' | 'fails'; note: string };
  findings: Finding[];
  strengths: string[];
  previous: Followup[];
  /** What would bring it to the pass bar, biggest gain first. Empty only when it already scores there. */
  path_to_nine: { steps: PathStep[]; reachable: boolean; ceiling: string };
}
export interface Usage { promptTokenCount?: number; candidatesTokenCount?: number; thoughtsTokenCount?: number }
export interface TechCheck { name: string; ok: boolean; detail: string }

/** The loop stops here and hands the remaining findings to the owner. Two models agreeing can circle or sand off bold choices. */
export const MAX_ROUNDS = 3;
/** Score Gemini must give, with no blocker or major finding and every tech check passing. */
export const DEFAULT_PASS_BAR = 9.0;
export const DEFAULT_MODEL = 'gemini-4-neon';
/** USD per 1M tokens, Gemini API paid tier (gemini-4-neon, Nov 2026). Thinking tokens bill as output. */
export const PRICE = { inputPerM: 3, outputPerM: 15 };

/** Frames per second Gemini samples. Its default is 1 fps, which misses one-frame flashes and pops in a short reel. */
export function samplingFps(kind: Kind, durationS: number): number {
  if (kind === 'long' || durationS > 240) return 1;
  if (durationS > 90) return 2;
  return 4;
}

const RUBRIC: { area: Area; kinds: Kind[] | 'all'; text: string }[] = [
  { area: 'hook', kinds: 'all', text: 'Frame one is already moving and is the most striking image in the piece, or its promise. No fade from black, no empty or abstract-only opening (gradient, fog, starfield with nothing acting in it). Something happens before 3 s the eye has not seen before. On reels and Shorts the hook line is on screen from frame one and the sung or spoken hook starts within 0.5 s.' },
  { area: 'rhythm', kinds: 'all', text: 'Peak, mellow, peak: a hook peak (0-2 s), a breath, a second peak by about 8-12 s, a valley for the line that lands the meaning, a final peak, then the quiet end. While energy is high, a pattern break every 2-3 s (new scale, cut on a word, sound hit, speed ramp). Flag any stretch where one composition holds longer than its idea needs, or where motion stalls on a peak line.' },
  { area: 'transitions', kinds: 'all', text: 'Every transition is motivated and moves the story forward. Flag jarring default cuts, dark-to-blinding-white flash cuts, jump cuts that read as mistakes, and repeated identical transitions.' },
  { area: 'captions', kinds: 'all', text: 'On-screen text is readable on a phone at a glance: strong contrast against what is behind it, a consistent size, clear of the top bar and the bottom caption/button zone, on screen long enough to read, and timed to the words. Flag spelling errors, cut-off words, and any em dash in on-screen text.' },
  { area: 'framing', kinds: 'all', text: 'Nothing that carries the piece leaves the frame by accident: heads, hands doing the action, the key object. Flag awkward crops and subjects drifting out of shot.' },
  { area: 'presence', kinds: 'all', text: 'NDCH is grounded, strong and masculine. Figures move with purpose (walking, running, training, working). Flag any dancing, swaying, soft or posed movement, and any figure that just stands still while the piece needs energy.' },
  { area: 'artifacts', kinds: 'all', text: 'Generation and render artifacts: morphing faces or hands, extra or melting fingers, a wrong number of ears, eyes, legs or tails on an animal (count them again after every head turn), objects that change shape between frames, limbs clipping through bodies or walls, pose pops, flicker, banding, compression blocks, frozen frames, black frames.' },
  { area: 'audio', kinds: 'all', text: 'Audio: clipping or distortion, dead air, music that drowns the voice or lyrics, flat dynamics where a peak should hit, sound hits that miss the cut they belong to, an abrupt cut-off at the end.' },
  { area: 'ending', kinds: 'all', text: 'It ends shortly after the last spoken or sung line, with no long hold. Where there is an end title (number, TITLE, closing line), it is clearly readable and fades cleanly at the very end.' },
  { area: 'loop', kinds: ['reel', 'short'], text: 'The last frame flows into the first so the loop restarts cleanly, with no visible jump in picture or sound.' },
  { area: 'story', kinds: 'all', text: 'A stranger who scrolls onto it gets the idea without context. The argument is shown, not only said: when a line names a mechanism, a shot makes it visible. It never reads as an announcement or the creator\'s personal story. The tone is dark, gritty and motivational, never bright or cheery.' },
];

export function rubricFor(kind: Kind): { area: Area; text: string }[] {
  return RUBRIC.filter((r) => r.kinds === 'all' || r.kinds.includes(kind)).map(({ area, text }) => ({ area, text }));
}

const KIND_LABEL: Record<Kind, string> = {
  reel: 'a vertical short-form reel (Instagram Reels, TikTok, YouTube Shorts) meant to loop',
  short: 'a vertical YouTube Short cut from a longer video, meant to loop',
  freq: 'an NDCH FREQ affirmation music video (song with binaural beats under it)',
  realms: 'an NDCH REALMS music video',
  long: 'a horizontal long-form YouTube video',
};

export function buildPrompt(o: { kind: Kind; title: string; round: number; previous?: Finding[]; tech: TechCheck[]; durationS: number }): string {
  const rubric = rubricFor(o.kind).map((r, i) => `${i + 1}. [${r.area}] ${r.text}`).join('\n');
  const tech = o.tech.map((t) => `- ${t.name}: ${t.ok ? 'OK' : 'FAIL'} (${t.detail})`).join('\n');
  const prev = o.previous?.length
    ? `\nThis is round ${o.round}. The previous round raised these findings. For each one, say in "previous" whether this render fixed it:\n${o.previous.map((f) => `- [${f.start}-${f.end}] ${f.area}: ${f.issue}`).join('\n')}\n`
    : '';
  return `You are a senior short-form video editor reviewing "${o.title}", ${KIND_LABEL[o.kind]}, ${o.durationS.toFixed(1)} s long, before it is published. Watch the whole video and listen to the audio together.

Grade it against this house standard. Report only what you can see or hear in this file, with timestamps (m:ss.s) precise to the moment it happens.
${rubric}

Measured by machine already (do not re-judge these numbers, but you may say what they sound like):
${tech}
${prev}
Rules for your notes:
- Every finding names the exact moment, what is wrong, and one concrete fix an editor working in code (ffmpeg, Remotion, three.js) can make.
- Severity: "blocker" = would embarrass the brand or lose most viewers (broken hook, visible glitch, unreadable text, audio fault). "major" = clearly weaker than top accounts in the niche. "minor" = polish.
- Do not suggest dancing, cheerful or bright tone, emoji, posting-schedule promises, or em dashes; they break the brand. Do not ask for a different concept: judge the execution of this one.
- Do not invent problems to fill a list. If a part works, say so in strengths. If you cannot judge something (for example a frame too fast to see), say so in the summary instead of guessing.
- Score 0-10 against what top creators in this niche post today. 9+ means it would hold its own next to them as is. Be strict; a generous score costs the brand.
- If the score is under ${DEFAULT_PASS_BAR}, fill "path_to_nine": what exactly would bring this to a 9. Rank the changes by how much score each buys ("gain", in points), biggest first, and give each its effort: ${PATH_EFFORTS.map((e) => `"${e}"`).join(', ')}. The gains have to add up honestly. Set "reachable" to false if this piece cannot reach 9 without a rebuild, and say in "ceiling" what would still hold it down. At 9 or above, leave "steps" empty.

Return JSON only, in the schema given.`;
}

/** Gemini responseSchema (OpenAPI subset, uppercase types). */
export const RESPONSE_SCHEMA = {
  type: 'OBJECT',
  properties: {
    score: { type: 'NUMBER' },
    summary: { type: 'STRING' },
    hook: { type: 'OBJECT', properties: { verdict: { type: 'STRING', enum: ['stops the scroll', 'weak', 'fails'] }, note: { type: 'STRING' } }, required: ['verdict', 'note'] },
    findings: {
      type: 'ARRAY',
      items: {
        type: 'OBJECT',
        properties: {
          start: { type: 'STRING' }, end: { type: 'STRING' },
          area: { type: 'STRING', enum: [...AREAS] },
          severity: { type: 'STRING', enum: ['blocker', 'major', 'minor'] },
          issue: { type: 'STRING' }, fix: { type: 'STRING' },
        },
        required: ['start', 'end', 'area', 'severity', 'issue', 'fix'],
      },
    },
    strengths: { type: 'ARRAY', items: { type: 'STRING' } },
    path_to_nine: {
      type: 'OBJECT',
      properties: {
        steps: { type: 'ARRAY', items: { type: 'OBJECT', properties: { change: { type: 'STRING' }, gain: { type: 'NUMBER' }, effort: { type: 'STRING', enum: [...PATH_EFFORTS] } }, required: ['change', 'gain', 'effort'] } },
        reachable: { type: 'BOOLEAN' }, ceiling: { type: 'STRING' },
      },
      required: ['steps', 'reachable', 'ceiling'],
    },
    previous: { type: 'ARRAY', items: { type: 'OBJECT', properties: { issue: { type: 'STRING' }, resolved: { type: 'BOOLEAN' }, note: { type: 'STRING' } }, required: ['issue', 'resolved', 'note'] } },
  },
  required: ['score', 'summary', 'hook', 'findings', 'strengths', 'previous', 'path_to_nine'],
} as const;

const SEV: Severity[] = ['blocker', 'major', 'minor'];
const str = (v: unknown) => (typeof v === 'string' ? v.trim() : '');

/** Validate Gemini's JSON. Throws on anything that is not a usable review rather than passing a broken one as PASS. */
export function parseReview(raw: string): Review {
  let j: Record<string, unknown>;
  try { j = JSON.parse(raw.replace(/^```(?:json)?\s*|\s*```$/g, '')); } catch { throw new Error(`Gemini did not return JSON: ${raw.slice(0, 200)}`); }
  const score = Number(j.score);
  if (!Number.isFinite(score)) throw new Error('review has no numeric score');
  if (!Array.isArray(j.findings)) throw new Error('review has no findings array');
  const hook = (j.hook ?? {}) as Record<string, unknown>;
  const verdict = ['stops the scroll', 'weak', 'fails'].includes(str(hook.verdict)) ? (str(hook.verdict) as Review['hook']['verdict']) : 'weak';
  const findings: Finding[] = (j.findings as Record<string, unknown>[]).map((f) => ({
    start: str(f.start) || '0:00.0',
    end: str(f.end) || str(f.start) || '0:00.0',
    area: (AREAS as readonly string[]).includes(str(f.area)) ? (str(f.area) as Area) : 'story',
    severity: SEV.includes(str(f.severity) as Severity) ? (str(f.severity) as Severity) : 'major',
    issue: str(f.issue),
    fix: str(f.fix),
  })).filter((f) => f.issue);
  findings.sort((a, b) => SEV.indexOf(a.severity) - SEV.indexOf(b.severity) || toSeconds(a.start) - toSeconds(b.start));
  const path = (j.path_to_nine ?? {}) as Record<string, unknown>;
  const steps: PathStep[] = (Array.isArray(path.steps) ? (path.steps as Record<string, unknown>[]) : []).map((x) => ({
    change: str(x.change),
    gain: Number.isFinite(Number(x.gain)) ? Math.max(0, Number(x.gain)) : 0,
    effort: (PATH_EFFORTS as readonly string[]).includes(str(x.effort)) ? (str(x.effort) as PathEffort) : 'new animation or footage',
  })).filter((x) => x.change).sort((a, b) => b.gain - a.gain);
  return {
    score: Math.max(0, Math.min(10, score)),
    summary: str(j.summary),
    hook: { verdict, note: str(hook.note) },
    findings,
    strengths: Array.isArray(j.strengths) ? (j.strengths as unknown[]).map(str).filter(Boolean) : [],
    previous: Array.isArray(j.previous)
      ? (j.previous as Record<string, unknown>[]).map((p) => ({ issue: str(p.issue), resolved: p.resolved === true, note: str(p.note) })).filter((p) => p.issue)
      : [],
    path_to_nine: { steps, reachable: path.reachable === true, ceiling: str(path.ceiling) },
  };
}

/** "1:05.3", "65.3", "0:05" → seconds. Unparseable → 0. */
export function toSeconds(t: string): number {
  const parts = t.trim().split(':').map(Number);
  if (parts.some((n) => !Number.isFinite(n))) return 0;
  return parts.reduce((acc, n) => acc * 60 + n, 0);
}

export function costUsd(u: Usage): number {
  const input = u.promptTokenCount ?? 0;
  const output = (u.candidatesTokenCount ?? 0) + (u.thoughtsTokenCount ?? 0);
  return (input * PRICE.inputPerM + output * PRICE.outputPerM) / 1e6;
}

export type Verdict = 'PASS' | 'NEEDS WORK' | 'STOP: round cap';
export function verdict(r: Review, tech: TechCheck[], round: number, passBar = DEFAULT_PASS_BAR): Verdict {
  const clean = r.score >= passBar && !r.findings.some((f) => f.severity !== 'minor') && tech.every((t) => t.ok) && r.hook.verdict === 'stops the scroll';
  if (clean) return 'PASS';
  return round >= MAX_ROUNDS ? 'STOP: round cap' : 'NEEDS WORK';
}

export function roundAllowed(round: number, force: boolean): boolean {
  return Number.isInteger(round) && round >= 1 && (round <= MAX_ROUNDS || force);
}

/** The answer to "what would make this a 9?" with a running score, so it is never left out of a report. */
export function pathLines(r: Review): string[] {
  const p = r.path_to_nine;
  if (!p.steps.length) return ['- **MISSING.** Ask the reviewer before reporting this score to the owner (rule 45).'];
  let at = r.score;
  return [
    ...p.steps.map((x, i) => { at = Math.min(10, at + x.gain); return `${i + 1}. ${x.change} (+${x.gain.toFixed(1)}, to ${at.toFixed(1)}) [${x.effort}]`; }),
    `- Reachable without a rebuild: **${p.reachable ? 'yes' : 'no'}**${p.ceiling ? `. ${p.ceiling}` : ''}`,
  ];
}

export function renderMarkdown(o: { title: string; file: string; sha256: string; model: string; round: number; review: Review; tech: TechCheck[]; verdict: Verdict; usd: number; passBar: number }): string {
  const r = o.review;
  const lines = [
    `# Gemini review: ${o.title} (round ${o.round} of ${MAX_ROUNDS})`,
    '',
    `**${o.verdict}** · score ${r.score.toFixed(1)} (pass bar ${o.passBar}) · hook: ${r.hook.verdict} · ${o.model} · $${o.usd.toFixed(3)}`,
    '',
    `File: \`${o.file}\` (sha256 ${o.sha256.slice(0, 12)})`,
    '',
    r.summary,
    '',
    `**Hook:** ${r.hook.note}`,
    '',
    '## Machine checks',
    ...o.tech.map((t) => `- ${t.ok ? '✓' : '✗'} ${t.name}: ${t.detail}`),
    '',
    '## Findings',
    ...(r.findings.length ? r.findings.map((f) => `- **${f.severity}** \`${f.start}–${f.end}\` ${f.area}: ${f.issue}\n  - Fix: ${f.fix}`) : ['- none']),
  ];
  if (r.score < o.passBar) lines.push('', `## What would bring it to a ${o.passBar}`, ...pathLines(r));
  if (r.previous.length) lines.push('', '## Previous round', ...r.previous.map((p) => `- ${p.resolved ? '✓ fixed' : '✗ still there'}: ${p.issue}${p.note ? ` (${p.note})` : ''}`));
  if (r.strengths.length) lines.push('', '## Working', ...r.strengths.map((s) => `- ${s}`));
  lines.push('', '## Triage (fill in before the next round)', '', '| Finding | Fixed / rejected | Why |', '|---|---|---|', ...r.findings.map((f) => `| ${f.start} ${f.area} | | |`));
  return lines.join('\n') + '\n';
}

/** Folder-safe slug for a title: "031 | SAME IRON" → "031_SAME_IRON". */
export const slug = (t: string) => t.normalize('NFKD').replace(/[^A-Za-z0-9]+/g, '_').replace(/^_|_$/g, '').toUpperCase() || 'UNTITLED';
