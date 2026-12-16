/**
 * NDCH copy lint: the written-copy half of "nothing unpolished goes public".
 *
 * Errors are the owner's hard rules, checked on every draft post kit (validatePost) and on the reel's
 * on-screen captions (release gate, check "caption-copy"):
 *   - no em dashes (U+2014, U+2015) anywhere: captions, descriptions, bios, burned-in captions
 *   - no en dash used as a dash (" – "); a range like 5–10 is fine
 *   - no invisible characters (zero-width spaces, BOMs, soft hyphens...). The joiners inside an emoji
 *     sequence (💪🏾, ❤️‍🔥) are part of the emoji and allowed.
 *   - no "noise" and no "the work": the owner reads both as AI overuse
 *
 * Warnings are judgement calls from the slop lexicon (config/copy-lint/slop.json, adapted from
 * Jakeschincariol/instagram-agent-skill, MIT): stock words, stock phrases and template shapes. They never block.
 *
 * fixCopy() makes only the mechanical fixes (dashes, invisible characters). Wording is never rewritten by code.
 */
import { readFileSync } from 'node:fs';
import { join } from 'node:path';

export interface CopyFinding { rule: string; match: string; message: string }
export interface CopyLint { errors: CopyFinding[]; warnings: CopyFinding[] }

interface LexEntry { find: string; replace: string; family: string }
interface LexStructure { id: string; name: string; regex: string; flags: string; fix: string; /** matches needed to warn (default 1) */ min?: number }
interface Lexicon { words: LexEntry[]; phrases: LexEntry[]; structures: LexStructure[] }

export const SLOP_PATH = join(process.cwd(), 'config', 'copy-lint', 'slop.json');

const EM_DASH = /[—―]/u;
const SPACED_EN_DASH = /\s–\s/u;
/** Unicode format characters (Cf): invisible in the feed, a copy-paste fingerprint. */
const FORMAT_CHAR = /\p{Cf}/u;
const EMOJI = /\p{Extended_Pictographic}|\p{Emoji_Modifier}|\p{Regional_Indicator}/u;
export const BANNED_PHRASES: { re: RegExp; why: string }[] = [
  { re: /\bnoise\b/iu, why: '"noise" reads as AI overuse in NDCH copy' },
  { re: /\bthe work\b/iu, why: '"the work" reads as AI overuse in NDCH copy' },
];

let cached: Lexicon | undefined;
export function loadLexicon(path = SLOP_PATH): Lexicon {
  if (path !== SLOP_PATH) return JSON.parse(readFileSync(path, 'utf8')) as Lexicon;
  cached ??= JSON.parse(readFileSync(path, 'utf8')) as Lexicon;
  return cached;
}

const escape = (s: string) => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
const wordRe = (find: string) => new RegExp(`\\b${escape(find).replace(/ /g, '\\s+')}\\b`, 'iu');

const isTag = (c: string | undefined) => !!c && c.codePointAt(0)! >= 0xe0020 && c.codePointAt(0)! <= 0xe007f;

/**
 * Format characters (Cf) that are not part of an emoji sequence. A zero-width joiner straight after an emoji
 * (or its variation selector) and the tag characters of a subdivision flag belong to the emoji and are kept.
 */
export function strayInvisibles(text: string): { index: number; cp: string }[] {
  const chars = [...text];
  const out: { index: number; cp: string }[] = [];
  for (let i = 0; i < chars.length; i++) {
    const c = chars[i];
    if (!FORMAT_CHAR.test(c)) continue;
    const cp = c.codePointAt(0)!;
    let prev = i - 1;
    while (prev >= 0 && chars[prev] === '️') prev--;
    const afterEmoji = prev >= 0 && (EMOJI.test(chars[prev]) || isTag(chars[prev]));
    const inEmoji = (cp === 0x200d || isTag(c)) && afterEmoji;
    if (!inEmoji) out.push({ index: i, cp: `U+${cp.toString(16).toUpperCase().padStart(4, '0')}` });
  }
  return out;
}

export function lintCopy(text: string, lex: Lexicon = loadLexicon()): CopyLint {
  const errors: CopyFinding[] = [];
  const warnings: CopyFinding[] = [];
  const em = EM_DASH.exec(text);
  if (em) errors.push({ rule: 'em-dash', match: em[0], message: `em dash (${[...text].filter((c) => EM_DASH.test(c)).length}x); NDCH copy never uses em dashes` });
  if (SPACED_EN_DASH.test(text)) errors.push({ rule: 'en-dash', match: '–', message: 'en dash used as a dash; use a comma, a full stop or a new line' });
  const inv = strayInvisibles(text);
  if (inv.length) errors.push({ rule: 'invisible', match: inv[0].cp, message: `${inv.length} invisible character(s) (${[...new Set(inv.map((x) => x.cp))].join(', ')}); delete them` });
  for (const b of BANNED_PHRASES) {
    const m = b.re.exec(text);
    if (m) errors.push({ rule: 'banned-phrase', match: m[0], message: b.why });
  }
  for (const e of [...lex.phrases, ...lex.words]) {
    const m = wordRe(e.find).exec(text);
    if (m) warnings.push({ rule: `slop:${e.family}`, match: m[0], message: `stock wording "${m[0]}"${e.replace ? `; plainer: "${e.replace}"` : ''}` });
  }
  for (const s of lex.structures) {
    const all = [...text.matchAll(new RegExp(s.regex, s.flags.includes('g') ? s.flags : `${s.flags}g`))];
    if (all.length >= (s.min ?? 1)) warnings.push({ rule: `shape:${s.id}`, match: all[0][0].trim().slice(0, 60), message: `${s.name}. ${s.fix}` });
  }
  return { errors, warnings };
}

/** Mechanical fixes only: a "—" divider line is dropped, other em dashes become a comma, spaced en dashes a comma, stray invisibles go. */
export function fixCopy(text: string): string {
  const drop = new Set(strayInvisibles(text).map((x) => x.index));
  let t = [...text].filter((_, i) => !drop.has(i)).join('');
  t = t.replace(/(^|\n)[ \t]*[—―][ \t]*(?=\n|$)/gu, '$1');   // a line that is only a dash: the signature divider
  t = t.replace(/(\n{2})\n+/g, '$1');
  t = t.replace(/\s*[—―]\s*/gu, ', ');
  t = t.replace(/\s–\s/gu, ', ');
  t = t.replace(/,\s*([,.;:!?])/g, '$1');
  return t;
}

/** One line per finding, for CLI output and validatePost messages. */
export function describe(where: string, f: CopyFinding): string {
  return `${where}: ${f.message}${f.match && !f.message.includes(f.match) ? ` ("${f.match}")` : ''}`;
}
