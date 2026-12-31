/**
 * NDCH post kit: the published copy for every reel, one JSON file per reel in posts/reels/.
 *
 * File name: <posting>_<TITLE>.json (the public posting number printed on the cover, e.g. 026_INVENTORY).
 * Add a reel by copying an existing file and editing it; `npm run posts` prints any reel's copy,
 * and `npm run posts -- --write` regenerates posts/POST_KIT.md.
 */
import { existsSync, readFileSync, readdirSync } from 'node:fs';
import { join } from 'node:path';
import { resolveBinaural, validateBinaural, type TrackBinaural } from './binaural.ts';
import { describe, lintCopy } from './copy-lint.ts';

export const PLATFORMS = ['youtube', 'instagram', 'tiktok', 'facebook', 'linkedin', 'x'] as const;
export type Platform = (typeof PLATFORMS)[number];

/** Field order per platform, with labels and hard limits where the platform has one. */
export const FIELDS: Record<Platform, { key: string; label: string; required: boolean; max?: number }[]> = {
  youtube: [
    { key: 'title', label: 'Title', required: true, max: 100 },
    { key: 'description', label: 'Description', required: true, max: 5000 },
    { key: 'pinned_comment', label: 'Pinned comment', required: false },
  ],
  instagram: [
    { key: 'caption', label: 'Caption', required: true, max: 2200 },
    { key: 'first_comment', label: 'First comment (pin it)', required: false },
  ],
  tiktok: [
    { key: 'caption', label: 'Caption', required: true, max: 4000 },
    { key: 'first_comment', label: 'First comment (pin it)', required: false },
  ],
  facebook: [
    { key: 'title', label: 'Title', required: true },
    { key: 'description', label: 'Description', required: true },
    { key: 'first_comment', label: 'First comment', required: false },
  ],
  linkedin: [
    { key: 'title', label: 'Video title', required: true },
    { key: 'post', label: 'Post text', required: true, max: 3000 },
  ],
  x: [
    { key: 'text', label: 'Post text', required: true, max: 280 },
    { key: 'video', label: 'Video', required: false },
    { key: 'first_reply', label: 'First reply', required: false },
  ],
};

/** Hashtag caps we hold ourselves to (Instagram allows at most 5; TikTok captions carry none). */
// TikTok carries hashtags too (the creator's rule: hashtags wherever the platform allows, for reach), as a last line.
export const MAX_HASHTAGS: Partial<Record<Platform, number>> = { instagram: 5, tiktok: 5, facebook: 3, linkedin: 3 };


/**
 * Rule (from 2026-10-28): every post carries a location tag naming a real, monumental landmark
 * whose story echoes the reel's idea. Use it on Instagram, TikTok, Facebook and YouTube (Studio:
 * "Video location"); LinkedIn has no location field. `why` records the link, for us, not the post.
 */
export const LOCATION_PLATFORMS = 'Instagram, TikTok, Facebook, YouTube (Video location)';

export const POST_STATUSES = ['draft', 'scheduled', 'posted'] as const;

export interface ReelPost {
  posting: string;
  /** Roman numeral for a repost where an earlier cut is live ("II"): YouTube, TikTok and Facebook must then show "024 II" (docs/NUMBERING.md). */
  edition?: string;
  title: string;
  engine_id?: string;
  emoji?: string;
  status: (typeof POST_STATUSES)[number];
  schedule?: Partial<Record<Platform, string>>;
  /** instagram: a separate Instagram feed/Reel cover when it differs from the vertical one. */
  cover?: { vertical?: string; horizontal?: string; instagram?: string };
  /**
   * The reel's symbol: a still posted to the Instagram grid beside its reel (the grid pairs each reel
   * with its symbol). Caption format: "NNN | TITLE", blank line, two short lines, then #NDCH + up to 2.
   */
  symbol?: { image: string; caption: string; place?: string; alt_text?: string; /** Multi-slide symbol (Instagram carousel), in posting order; slide 1 is `image`. */ carousel?: string[] };
  alt_text?: string;
  /** Free-text posting note shown under the status line (e.g. which platforms are a backfill). */
  note?: string;
  /** `search`: other names to try, in order, when an app's location search doesn't list `name` (TikTok's China data is thin). */
  location: { name: string; why: string; search?: string[] };
  /** 'freq' for NDCH FREQ (posts/freq/), 'realms' for NDCH REALMS (posts/realms/); omitted for the DreamForge reels (posts/reels/). */
  series?: 'freq' | 'realms' | 'artifact';
  /** FREQ and REALMS: the binaural bed under the song (lib/binaural.ts). Required from FREQ 002 on and for every REALMS track. */
  binaural?: TrackBinaural;
  /** REALMS: the GitHub release that holds this track's upload files (they never go into git). */
  release?: { tag: string; url: string };
  /**
   * The song's _hook clip (15 to 25 s, 9:16, captions on) posted as its own reel on Instagram, TikTok and
   * Facebook. `caption` follows the series copy rules and says where the full video is; `points_to`
   * names that full video for us (e.g. "YouTube: REALMS 004 | GENESIS"). Required for every REALMS track.
   */
  hook_reel?: { file: string; caption: string; points_to: string; first_comment?: string };
  /**
   * A still carousel, in posting order: `slides` (4:5) for Instagram and Facebook; `tiktok` (9:16, the
   * same slides in the same order) for TikTok photo mode. Paths are relative to the repo root.
   */
  carousel?: { slides: string[]; tiktok?: string[] };
  /**
   * The sound to add where the platform lets a post carry one (TikTok photo mode, Instagram carousel
   * music). It must already be live on that platform, so name the post whose original sound it is.
   */
  sound?: { title: string; from_post: string; why: string; how: Partial<Record<Platform, string>> };
  platforms: Record<Platform, Record<string, string>>;
}

/** Number as printed in titles: "026" for a reel, "FREQ 001" for a FREQ track, "REALMS 004" for a REALMS track. */
export const label = (p: ReelPost) => (p.series === 'freq' ? `FREQ ${p.posting}` : p.series === 'realms' ? `REALMS ${p.posting}` : p.series === 'artifact' ? `ARTIFACT ${p.posting}` : p.posting);
/** FREQ posts to YouTube and Instagram for now; REALMS also cuts for TikTok and Facebook; LinkedIn is optional for both. */
const REQUIRED: Record<'reel' | 'freq' | 'realms' | 'artifact', readonly Platform[]> = {
  /** X is every post's sixth platform (owner's rule, Dec 22, 2026); posts still missing it are listed at the top of POST_KIT.md. */
  reel: PLATFORMS.filter((k) => k !== 'x'),
  freq: ['youtube', 'instagram'],
  realms: ['youtube', 'instagram', 'tiktok', 'facebook'],
  /** Art posts (internal series 'artifact'): stills or carousels; the posting number is an internal id, never posted. */
  artifact: ['instagram'],
};

export const POSTS_DIR = join(process.cwd(), 'posts', 'reels');
export const FREQ_DIR = join(process.cwd(), 'posts', 'freq');
export const REALMS_DIR = join(process.cwd(), 'posts', 'realms');
export const ARTIFACTS_DIR = join(process.cwd(), 'posts', 'artifacts');

export function loadPosts(dir = POSTS_DIR): ReelPost[] {
  return readdirSync(dir)
    .filter((f) => f.endsWith('.json'))
    .sort()
    .map((f) => JSON.parse(readFileSync(join(dir, f), 'utf8')) as ReelPost);
}

/** A posting id: three digits, optionally followed by one capital letter for a second take beside the first ("002B"). */
export const POSTING_ID = /^\d{3}[A-Z]?$/;

/** The number part of a posting id ("002B" → 2). */
export const postingNumber = (posting: string | undefined) => parseInt(posting ?? '', 10);

/** "2", "02", "002" → "002"; "2b", "002B" → "002B". */
const normPosting = (n: string) => n.replace(/^(\d{1,3})([a-z]?)$/i, (_, d: string, l: string) => d.padStart(3, '0') + l.toUpperCase());

/** Find a reel by posting number ("26", "026", "002B") or title ("inventory"); "freq 1" / "freq001" finds a FREQ track, "realms 2b" a REALMS one. */
export function findPost(posts: ReelPost[], query: string): ReelPost | undefined {
  const q = query.trim().toLowerCase();
  const fq = q.match(/^freq[\s_-]*(\d{1,3}[a-z]?)$/);
  if (fq) return posts.find((p) => p.series === 'freq' && p.posting === normPosting(fq[1]));
  const aq = q.match(/^artifact[\s_-]*(\d{1,3}[a-z]?)$/);
  if (aq) return posts.find((p) => p.series === 'artifact' && p.posting === normPosting(aq[1]));
  const rq = q.match(/^realms?[\s_-]*(\d{1,3}[a-z]?)$/);
  if (rq) return posts.find((p) => p.series === 'realms' && p.posting === normPosting(rq[1]));
  return posts.find((p) => (!p.series && p.posting === normPosting(q)) || [p.title.toLowerCase(), p.title.toLowerCase().replace(/^the /, '')].includes(q));
}

/** Distinct hashtags; platforms treat #Focus and #focus as one tag, so they count once. */
export function hashtags(text: string): string[] {
  const seen = new Set<string>();
  return (text.match(/#[\p{L}\p{N}_]+/gu) ?? []).filter((t) => !seen.has(t.toLowerCase()) && seen.add(t.toLowerCase()));
}

/**
 * Medical-claim words FREQ copy may not use. Binaural beats have mixed evidence for mood and focus
 * and none for healing; the copy speaks to how a track feels, never to treating anything.
 */
/**
 * Listening note every FREQ track from 003 on carries in its YouTube and Facebook descriptions, word for word.
 * It is the one place FREQ copy may say "medical treatment", because it says FREQ is not one.
 */
export const FREQ_LISTENING_NOTE =
  'Mixed with a binaural beat; best with headphones at a comfortable volume. Not for use while driving. If you have epilepsy or a seizure disorder, check with your doctor before listening. FREQ is music, not medical treatment.';

/** FREQ 001 and 002 were scheduled before the note existed; their live copy is left as it is. */
export const FREQ_NOTE_FROM = 3;

/** The same listening note under the REALMS name. Every REALMS track carries it; none was posted before it existed. */
export const REALMS_LISTENING_NOTE = FREQ_LISTENING_NOTE.replace('FREQ is music', 'REALMS is music');

/** The listening note a post must carry, or undefined if its series or number is exempt. */
export function listeningNote(p: Pick<ReelPost, 'series' | 'posting'>): string | undefined {
  if (p.series === 'realms') return REALMS_LISTENING_NOTE;
  if (p.series === 'freq' && postingNumber(p.posting) >= FREQ_NOTE_FROM) return FREQ_LISTENING_NOTE;
  return undefined;
}

export const FREQ_CLAIM_WORDS = /\b(heal(s|ing)?|cure[sd]?|immun\w*|trauma|cells?|dna|therapy|therapeutic|treat(s|ment)?|anxiety|depression|insomnia|pain relief|detox)\b/i;

/** FREQ 001 was released before binaural beds; every later track carries one and says to use headphones. */
/** Heart emojis never go in NDCH copy (Dr. Nkrumah's rule, Nov 2026); FREQ uses 💪 instead. */

/**
 * The FREQ signature, from FREQ 002 on: every track opens "Today's frequency:" with its
 * affirmation and keeps "Headphones on. Say it back." The series intro ("The reels change
 * how you see…") ran once on FREQ 001 and is not repeated.
 */
export const FREQ_SIGNATURE = { open: "Today's frequency:", close: 'Headphones on. Say it back.' };
export const FREQ_SERIES_INTRO = /the reels change how you see/i;
function freqSignatureIssues(p: ReelPost, where: string): string[] {
  if (p.series !== 'freq' || postingNumber(p.posting) < 2) return [];
  const out: string[] = [];
  for (const [plat, key] of [['youtube', 'description'], ['instagram', 'caption'], ['facebook', 'description'], ['tiktok', 'caption']] as const) {
    const v = p.platforms?.[plat]?.[key];
    if (!v) continue;
    if (!v.includes(FREQ_SIGNATURE.open) || !v.includes(FREQ_SIGNATURE.close)) out.push(`${where}: ${plat}.${key} needs the FREQ signature ("${FREQ_SIGNATURE.open} …" and "${FREQ_SIGNATURE.close}")`);
    if (FREQ_SERIES_INTRO.test(v)) out.push(`${where}: ${plat}.${key} repeats the FREQ series intro; FREQ 001 introduced the series`);
  }
  return out;
}

function validateFreq(p: ReelPost, where: string): string[] {
  const errs: string[] = [];
  // Drafts get the signature as a readiness warning; anything scheduled or posted must carry it.
  if (p.status !== 'draft') errs.push(...freqSignatureIssues(p, where));
  for (const [plat, copy] of Object.entries(p.platforms ?? {}))
    for (const [k, raw] of Object.entries(copy ?? {})) {
      const v = raw.split(FREQ_LISTENING_NOTE).join('').split(REALMS_LISTENING_NOTE).join('');
      if (FREQ_CLAIM_WORDS.test(v)) errs.push(`${where}: ${plat}.${k} makes a health claim ("${FREQ_CLAIM_WORDS.exec(v)![0]}"); FREQ copy describes the feeling, not a treatment`);
    }
  const note = listeningNote(p);
  if (note)
    for (const [plat, key] of [['youtube', 'description'], ['facebook', 'description']] as const) {
      const v = p.platforms?.[plat]?.[key];
      const name = p.series === 'realms' ? 'REALMS' : 'FREQ';
      if (v && !v.includes(note)) errs.push(`${where}: ${plat}.${key} must carry the ${name} listening note word for word (${name}_LISTENING_NOTE)`);
    }
  // A FREQ hook clip is optional, but when it's there it follows the same rules as a REALMS one.
  if (p.series === 'freq' && p.hook_reel) errs.push(...validateHookReel(p, where));
  if (postingNumber(p.posting) < 2 && !p.binaural) return errs;
  errs.push(...validateBinaural(p.binaural, `${where}: binaural`));
  for (const [plat, key] of [['youtube', 'description'], ['instagram', 'caption']] as const) {
    const v = p.platforms?.[plat]?.[key];
    if (v && !/headphones/i.test(v)) errs.push(`${where}: ${plat}.${key} must tell people to use headphones (binaural beats only work with one tone per ear)`);
  }
  return errs;
}

/**
 * REALMS copy rules (realms/README.md, Labeling): it names the protocol and the beat, uses hashtags on every
 * platform (TikTok included, up to 5), uses 💪 and never a heart emoji, and makes no posting-cadence promise.
 * Health-claim words and the headphones line are checked as for FREQ.
 */
export const HEART_EMOJI = /[\u2665\u2764\u2763\u{1F493}-\u{1F49F}\u{1F5A4}\u{1F90D}\u{1F90E}\u{1F9E1}\u{1FA75}-\u{1FA77}\u{1F60D}\u{1F618}\u{1F63B}\u{1F970}]/u;
export const CADENCE_PROMISE = /\b(every|each) (day|morning|night|week|weekday|month|monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b|\b(weekly|daily) (drops?|uploads?|releases?|posts?)\b|\bnew \w+ (every|each)\b|\b(coming|dropping) (soon|weekly|daily)\b/i;
export const REALMS_MAX_HASHTAGS: Partial<Record<Platform, number>> = { instagram: 5, tiktok: 5, facebook: 3, linkedin: 3 };
function validateRealms(p: ReelPost, where: string): string[] {
  const errs: string[] = [];
  const b = p.binaural && !validateBinaural(p.binaural).length ? resolveBinaural(p.binaural) : undefined;
  for (const [plat, copy] of Object.entries(p.platforms ?? {})) {
    for (const [k, v] of Object.entries(copy ?? {})) {
      if (HEART_EMOJI.test(v)) errs.push(`${where}: ${plat}.${k} has a heart emoji ("${HEART_EMOJI.exec(v)![0]}"); use 💪`);
      if (CADENCE_PROMISE.test(v)) errs.push(`${where}: ${plat}.${k} promises a posting cadence ("${CADENCE_PROMISE.exec(v)![0]}")`);
    }
    const body = copy?.caption ?? copy?.description ?? copy?.post ?? copy?.text ?? '';
    if (!hashtags(body).length) errs.push(`${where}: ${plat} has no hashtags (REALMS uses them on every platform)`);
  }
  errs.push(...validateHookReel(p, where, b));
  const name = p.binaural?.protocol;
  if (b && name) {
    // e.g. "DreamForge binaural · 9 Hz alpha": the protocol, then the beat, on one line.
    const line = new RegExp(`${name}[^\\n]*\\b${b.beat_hz}\\s?Hz`, 'i');
    for (const [plat, key] of [['youtube', 'description'], ['instagram', 'caption']] as const) {
      const v = p.platforms?.[plat]?.[key];
      if (v && !line.test(v)) errs.push(`${where}: ${plat}.${key} must name the protocol and the beat ("${name} binaural · ${b.beat_hz} Hz …")`);
    }
  }
  return errs;
}

/** The _hook reel (REALMS, and FREQ when it has one): its own caption, held to the REALMS rules, and it must point to the full video. */
export const HOOK_FILE = /_hook\.mp4$/;
const HOOK_MISSING = 'hook_reel is missing (every REALMS song posts a 15 to 25 s _hook reel that points to the full video)';
function validateHookReel(p: ReelPost, where: string, b?: ReturnType<typeof resolveBinaural>): string[] {
  const h = p.hook_reel;
  // A draft may still be waiting for its hook cut (a readiness warning); nothing goes out without one.
  if (!h) return p.status === 'draft' ? [] : [`${where}: ${HOOK_MISSING}`];
  const errs: string[] = [];
  if (!HOOK_FILE.test(h.file ?? '')) errs.push(`${where}: hook_reel.file must be the song's _hook.mp4`);
  if (!h.points_to?.trim()) errs.push(`${where}: hook_reel.points_to is empty (name the full video it points to)`);
  if (!/\bfull\b/i.test(h.caption ?? '')) errs.push(`${where}: hook_reel.caption must say where the full video is`);
  for (const [k, v] of [['caption', h.caption], ['first_comment', h.first_comment]] as const) {
    if (!v) continue;
    if (HEART_EMOJI.test(v)) errs.push(`${where}: hook_reel.${k} has a heart emoji ("${HEART_EMOJI.exec(v)![0]}"); use 💪`);
    if (CADENCE_PROMISE.test(v)) errs.push(`${where}: hook_reel.${k} promises a posting cadence ("${CADENCE_PROMISE.exec(v)![0]}")`);
    if (FREQ_CLAIM_WORDS.test(v)) errs.push(`${where}: hook_reel.${k} makes a health claim ("${FREQ_CLAIM_WORDS.exec(v)![0]}")`);
  }
  const tags = hashtags(h.caption ?? '').length;
  if (!tags || tags > 5) errs.push(`${where}: hook_reel.caption needs 1 to 5 hashtags (has ${tags})`);
  if (!/headphones/i.test(h.caption ?? '')) errs.push(`${where}: hook_reel.caption must tell people to use headphones`);
  const name = p.binaural?.protocol;
  if (b && name && !new RegExp(`${name}[^\\n]*\\b${b.beat_hz}\\s?Hz`, 'i').test(h.caption ?? ''))
    errs.push(`${where}: hook_reel.caption must name the protocol and the beat ("${name} binaural · ${b.beat_hz} Hz …")`);
  return errs;
}

/** From this posting on, a reel's symbol is a five-slide carousel, never a single still (INSTAGRAM_PLAYBOOK.md, Page rules 3 and 4). */
const CAROUSEL_FROM = 34;

/** Symbol stills keep the short grid format the account already uses (see 027 BEARING's symbol). */
function validateSymbol(p: ReelPost, where: string): string[] {
  const errs: string[] = [];
  const lines = p.symbol!.caption.split('\n');
  if (lines[0] !== `${p.posting} | ${p.title}`) errs.push(`${where}: symbol caption must start "${p.posting} | ${p.title}"`);
  if (lines[1] !== '') errs.push(`${where}: symbol caption needs a blank line after the title`);
  const tags = lines.at(-1)!.split(/\s+/);
  if (!tags.every((t) => t.startsWith('#')) || tags[0] !== '#NDCH' || tags.length > 3) errs.push(`${where}: symbol caption ends with one hashtag line: #NDCH plus up to 2`);
  if (lines.length - 3 > 3) errs.push(`${where}: symbol caption keeps to two or three short lines`);
  const c = p.symbol!.carousel;
  if (c && (c[0] !== p.symbol!.image || c.length < 2 || c.length > 20)) errs.push(`${where}: symbol carousel lists 2-20 slides and starts with symbol.image`);
  if (Number.parseInt(p.posting, 10) >= CAROUSEL_FROM && c?.length !== 5)
    errs.push(`${where}: from 034 a symbol is a five-slide carousel, not a single still (has ${c?.length ?? 0} slides)`);
  return errs;
}

/** What is already live on Instagram (posts/instagram/posted.json, captured from the account). */
export interface PostedIG { shortcode: string; url: string; format: 'reel' | 'photo'; posted_at: string; posted_ct: string; series: string; number: string | null; title: string | null; role: string; location: string | null; caption: string }
export function loadPostedIG(): PostedIG[] {
  // A missing log means nothing is recorded yet. A corrupt one must fail loudly: returning [] would
  // silently switch off the "repeats a live Instagram post" check.
  const path = join(process.cwd(), 'posts', 'instagram', 'posted.json');
  if (!existsSync(path)) return [];
  try { return JSON.parse(readFileSync(path, 'utf8')); } catch (err) {
    throw new Error(`posts/instagram/posted.json is not valid JSON: ${(err as Error).message}`);
  }
}
/** This post's live Instagram entries (reel and symbol), matched by series and number. */
export function postedOn(p: ReelPost, log = loadPostedIG()): PostedIG[] {
  const series = p.series === 'freq' ? 'FREQ' : p.series === 'artifact' ? 'Artifact' : 'Dreamforge';
  return log.filter((x) => x.series === series && x.number === p.posting);
}
const norm = (t: string) => t.toLowerCase().replace(/#\S+/g, '').replace(/[^a-z0-9]+/g, ' ').trim();
/** A symbol caption must be new: never a repeat of any caption already on the account. */
function validateNotRepeated(p: ReelPost, where: string, log: PostedIG[]): string[] {
  if (!p.symbol) return [];
  const mine = postedOn(p, log).filter((x) => x.role === 'symbol').map((x) => x.shortcode);
  const body = norm(p.symbol.caption.split('\n').slice(2, -1).join(' '));
  const clash = log.find((x) => !mine.includes(x.shortcode) && body && norm(x.caption).includes(body));
  return clash ? [`${where}: symbol caption repeats a live Instagram post (${clash.posted_ct.slice(0, 10)}, ${clash.url})`] : [];
}

/** Carousels: 2-20 slides on Instagram, the same count in 9:16 for TikTok, and every file present. */
export function validateCarousel(p: ReelPost, where: string): string[] {
  const errs: string[] = [];
  const c = p.carousel!;
  if (!c.slides?.length || c.slides.length < 2 || c.slides.length > 20) errs.push(`${where}: carousel.slides lists 2-20 images (Instagram's limit)`);
  if (c.tiktok && c.tiktok.length !== c.slides.length) errs.push(`${where}: carousel.tiktok must list the same slides, in the same order (${c.tiktok.length} vs ${c.slides.length})`);
  for (const f of [...(c.slides ?? []), ...(c.tiktok ?? [])]) if (!existsSync(join(process.cwd(), f))) errs.push(`${where}: carousel file missing: ${f}`);
  if (c.tiktok && p.platforms?.tiktok && !p.sound?.how?.tiktok) errs.push(`${where}: a TikTok photo post needs sound.how.tiktok (photo mode carries a sound)`);
  return errs;
}

/** Returns a list of problems; empty means the file is valid. */
/** Every public string in a kit: platform copy and the hook reel's caption and first comment. */
export function publicCopy(p: ReelPost): [string, string][] {
  const out: [string, string][] = [];
  for (const [plat, copy] of Object.entries(p.platforms ?? {}))
    for (const [k, v] of Object.entries(copy ?? {})) if (typeof v === 'string') out.push([`${plat}.${k}`, v]);
  for (const k of ['caption', 'first_comment'] as const) if (p.hook_reel?.[k]) out.push([`hook_reel.${k}`, p.hook_reel[k]!]);
  return out;
}

export function copyLintErrors(p: ReelPost, where: string): string[] {
  return publicCopy(p).flatMap(([field, v]) => lintCopy(v).errors.map((f) => describe(`${where}: ${field}`, f)));
}

export function validatePost(p: ReelPost, fileName?: string): string[] {
  const errs: string[] = [];
  const where = fileName ?? `${p.posting}_${p.title}`;
  if (!POSTING_ID.test(p.posting ?? '')) errs.push(`${where}: posting must be three digits, optionally with one capital letter (002B)`);
  if (!/^[A-Z][A-Z0-9 ']*$/.test(p.title ?? '')) errs.push(`${where}: title must be uppercase`);
  const expected = `${p.posting}_${p.title.replace(/'/g, '').replace(/ /g, '_')}.json`;
  if (fileName && fileName !== expected) errs.push(`${where}: file name should be ${expected}`);
  if (!POST_STATUSES.includes(p.status)) errs.push(`${where}: status must be one of ${POST_STATUSES.join(', ')}`);
  if (!p.location?.name?.trim()) errs.push(`${where}: location.name is empty (every post tags a monumental location)`);
  if (!p.location?.why?.trim()) errs.push(`${where}: location.why is empty (say how the landmark echoes the reel)`);
  for (const [plat, when] of Object.entries(p.schedule ?? {}))
    if (Number.isNaN(Date.parse(when as string))) errs.push(`${where}: schedule.${plat} is not a date`);
  const required = REQUIRED[p.series ?? 'reel'];
  for (const plat of PLATFORMS) {
    const copy = p.platforms?.[plat];
    if (!copy) { if (required.includes(plat)) errs.push(`${where}: missing ${plat}`); continue; }
    for (const f of FIELDS[plat]) {
      const v = copy[f.key];
      if (f.required && !v?.trim()) errs.push(`${where}: ${plat}.${f.key} is empty`);
      if (v && f.max && [...v].length > f.max) errs.push(`${where}: ${plat}.${f.key} is ${[...v].length} chars (max ${f.max})`);
    }
    const known = new Set(FIELDS[plat].map((f) => f.key));
    for (const k of Object.keys(copy)) if (!known.has(k)) errs.push(`${where}: ${plat}.${k} is not a known field`);
    const cap = (p.series === 'realms' ? REALMS_MAX_HASHTAGS : MAX_HASHTAGS)[plat];
    const body = copy.caption ?? copy.description ?? copy.post ?? '';
    if (cap !== undefined && hashtags(body).length > cap) errs.push(`${where}: ${plat} has ${hashtags(body).length} hashtags (max ${cap})`);
  }
  for (const [plat, copy] of Object.entries(p.platforms ?? {}))
    for (const [k, v] of Object.entries(copy ?? {}))
      if (typeof v === 'string' && HEART_EMOJI.test(v)) errs.push(`${where}: ${plat}.${k} has a heart emoji; NDCH copy never uses hearts (use 💪 on FREQ)`);
  // Copy lint (lib/copy-lint.ts): the hard rules block drafts, so nothing unpolished is scheduled. Live and
  // scheduled copy is already out; `npm run copy:lint -- --all` reports it without failing the kit.
  if (p.status === 'draft') errs.push(...copyLintErrors(p, where));
  if (p.series === 'freq' || p.series === 'realms') errs.push(...validateFreq(p, where));
  if (p.series === 'realms') errs.push(...validateRealms(p, where));
  if (p.symbol) errs.push(...validateSymbol(p, where), ...validateNotRepeated(p, where, loadPostedIG()));
  if (p.carousel) errs.push(...validateCarousel(p, where));
  if (p.edition !== undefined && !/^(II|III|IV|V|VI)$/.test(p.edition)) errs.push(`${where}: edition must be a Roman numeral from II`);
  const n = label(p);
  const nr = p.edition ? `${n} ${p.edition}` : n;
  if (p.edition && p.platforms?.facebook?.title && !p.platforms.facebook.title.endsWith(` ${nr}`)) errs.push(`${where}: facebook.title should end with "${nr}"`);
  if (p.series !== 'artifact' && p.platforms?.youtube?.title && !p.platforms.youtube.title.startsWith(`${nr} | ${p.title}`))
    errs.push(`${where}: youtube.title should start with "${nr} | ${p.title}"`);
  const tt = p.platforms?.tiktok?.caption;
  // Artifacts carry no public number or title line: the caption is the blurb alone.
  if (tt && p.series !== 'artifact') {
    const all = tt.split('\n');
    // an optional hashtag line may close the caption, after a blank line
    if (all.length >= 5 && /^#[\p{L}\p{N}_]+( #[\p{L}\p{N}_]+)*$/u.test(all[all.length - 1]) && all[all.length - 2] === '') all.splice(-2, 2);
    const [head, blank, line, ...rest] = all;
    // FREQ (from 002) may add its signature close as a second line under the affirmation.
    const signed = p.series === 'freq' && rest.length === 1 && rest[0].includes(FREQ_SIGNATURE.close);
    if (head !== `${nr}| ${p.title}` || blank !== '' || !line?.trim() || (rest.length && !signed))
      errs.push(`${where}: tiktok.caption must be "${nr}| ${p.title}", a blank line, then one line from the reel (a hashtag line may close it after a blank line)${p.series === 'freq' ? ' (FREQ may add the signature close as a second line)' : ''}`);
  }
  const li = p.platforms?.linkedin;
  if (li) {
    const head = `${n} | ${p.title}`;
    if (li.title !== head) errs.push(`${where}: linkedin.title should be "${head}"`);
    const blocks = (li.post ?? '').split('\n\n');
    if (blocks.length !== 4 || blocks[0] !== head || !/^#NDCH( #[\p{L}\p{N}_]+){0,2}$/u.test(blocks[3] ?? '') || blocks.slice(1, 3).some((b) => !b.trim() || b.includes('\n')))
      errs.push(`${where}: linkedin.post must be "${head}", the reel's line, one short paragraph, then #NDCH plus up to two topic hashtags, separated by blank lines`);
  }
  return errs;
}

/**
 * Things to fix before a post goes out, which don't make the file invalid:
 * a scheduled or posted reel with no cover, a cover file that isn't in the
 * repo, no alt text, and a "scheduled" post whose dates have all passed
 * (it has probably posted; set status to "posted" so the kit stays true).
 * Drafts are only checked for cover files they already name.
 */
export function readinessWarnings(p: ReelPost, root = process.cwd(), now = new Date()): string[] {
  const out: string[] = [];
  const where = `${label(p)} ${p.title}`;
  const live = p.status !== 'draft';
  if (!live) out.push(...freqSignatureIssues(p, where).map((w) => `${w} (draft)`));
  if (!live && p.series === 'realms' && !p.hook_reel) out.push(`${where}: ${HOOK_MISSING} (draft)`);
  if (live && !p.cover?.vertical) out.push(`${where}: no vertical cover listed`);
  for (const [kind, rel] of Object.entries(p.cover ?? {}))
    if (rel && !existsSync(join(root, rel))) out.push(`${where}: ${kind} cover ${rel} is not in the repo`);
  if (live && !p.alt_text?.trim()) out.push(`${where}: no alt text (screen readers and search use it)`);
  if (p.status === 'scheduled') {
    const dates = Object.values(p.schedule ?? {}).map((d) => Date.parse(d as string)).filter((d) => !Number.isNaN(d));
    if (!dates.length) out.push(`${where}: status is scheduled but no schedule date is set`);
    else if (Math.max(...dates) < now.getTime()) out.push(`${where}: every scheduled date has passed; set status to "posted" once it's live`);
  }
  return out;
}

function fmtWhen(iso: string): string {
  const d = new Date(iso);
  return d.toLocaleString('en-US', { timeZone: 'America/Chicago', weekday: 'short', month: 'short', day: 'numeric', hour: 'numeric', minute: '2-digit' }) + ' CT';
}

const LABEL: Record<Platform, string> = { youtube: 'YouTube', instagram: 'Instagram', tiktok: 'TikTok', facebook: 'Facebook', linkedin: 'LinkedIn', x: 'X' };

/** Markdown for one reel, optionally one platform. Text sits in fenced blocks so it copies exactly. */
export function renderPost(p: ReelPost, only?: Platform): string {
  const out: string[] = [`## ${label(p)} · ${p.title}`, ''];
  const meta = [`Status: ${p.status}`];
  if (p.engine_id) meta.push(`Engine: ${p.engine_id}`);
  for (const [plat, when] of Object.entries(p.schedule ?? {})) meta.push(`${LABEL[plat as Platform]}: ${fmtWhen(when as string)}`);
  out.push(meta.join(' · '), '');
  if (p.note) out.push(`Note: ${p.note}`, '');
  const live = postedOn(p);
  if (live.length) out.push(`On Instagram: ${live.map((x) => `${x.role} ${x.posted_ct.slice(0, 10)} (${x.url})`).join(' · ')}`, '');
  if (p.binaural && !validateBinaural(p.binaural).length) {
    const b = resolveBinaural(p.binaural);
    const tones = b.key_lock ? `base ${b.base_hz} Hz moved to the song's key, right = base + ${b.beat_hz} Hz` : `left ${b.left_hz} Hz / right ${b.right_hz} Hz`;
    out.push(`Binaural bed: ${b.source} · ${tones} · ${b.beat_hz} Hz beat · ${b.level_lu_below} LU under the song (\`npm run freq:binaural -- ${p.posting} <song>\`, then \`npm run freq:qc -- ${p.posting} --full … --short …\`)`, '');
  }
  if (p.cover?.vertical) out.push(`Covers: \`${p.cover.vertical}\`${p.cover.horizontal ? `, \`${p.cover.horizontal}\`` : ''}${p.cover.instagram ? ` · Instagram: \`${p.cover.instagram}\`` : ''}`, '');
  if (p.location?.name && only !== 'linkedin')
    out.push(
      `Location tag: \`${p.location.name}\` (${LOCATION_PLATFORMS})`,
      '',
      ...(p.location.search?.length
        ? [`If it isn't listed, search: ${p.location.search.map((n) => `\`${n}\``).join(' → ')}. If none of these show, leave it blank; never tag a look-alike.`, '']
        : []),
      `Why: ${p.location.why}`,
      '',
    );
  for (const plat of only ? [only] : PLATFORMS) {
    if (!p.platforms[plat]) continue;
    out.push(`### ${LABEL[plat]}`, '');
    for (const f of FIELDS[plat]) {
      const v = p.platforms[plat]?.[f.key];
      if (!v) continue;
      out.push(`**${f.label}**`, '', '```text', v, '```', '');
    }
  }
  if (p.hook_reel && (!only || ['instagram', 'tiktok', 'facebook'].includes(only)))
    out.push(`### Hook reel (Instagram, TikTok, Facebook)`, '', `File: \`${p.hook_reel.file}\` · its own reel · points to ${p.hook_reel.points_to} · same location tag`, '', '**Caption**', '', '```text', p.hook_reel.caption, '```', '',
      ...(p.hook_reel.first_comment ? ['**First comment (pin it)**', '', '```text', p.hook_reel.first_comment, '```', ''] : []));
  if (p.symbol && (!only || only === 'instagram'))
    out.push(`### Symbol (Instagram grid)`, '', `Image: \`${p.symbol.image}\`${p.symbol.place ? ` · ${p.symbol.place}` : ''} · same location tag as the reel`, '', '**Caption**', '', '```text', p.symbol.caption, '```', '',
      ...(p.symbol.carousel?.length ? ['**Carousel (in order)**', '', ...p.symbol.carousel.map((f, i) => `${i + 1}. \`${f}\``), ''] : []),
      ...(p.symbol.alt_text ? ['**Alt text**', '', '```text', p.symbol.alt_text, '```', ''] : []));
  if (p.carousel && (!only || ['instagram', 'facebook', 'tiktok'].includes(only))) {
    out.push('### Carousel (in order)', '', 'Instagram carousel and Facebook album (4:5):', '', ...p.carousel.slides.map((f, i) => `${i + 1}. \`${f}\``), '');
    if (p.carousel.tiktok?.length) out.push('TikTok photo mode (9:16, same order):', '', ...p.carousel.tiktok.map((f, i) => `${i + 1}. \`${f}\``), '');
  }
  if (p.sound && (!only || p.sound.how[only])) {
    out.push(`### Sound: ${p.sound.title}`, '', `From: ${p.sound.from_post} · ${p.sound.why}`, '');
    for (const [plat, how] of Object.entries(p.sound.how)) if (!only || plat === only) out.push(`- **${LABEL[plat as Platform]}:** ${how}`);
    out.push('');
  }
  if (p.alt_text && !only) out.push('### Alt text', '', '```text', p.alt_text, '```', '');
  return out.join('\n');
}

/** Series-level copy (Facebook page/series blurb, cover prompt) from posts/series.json. */
export interface SeriesInfo { name: string; facebook_title: string; facebook_blurb: string; cover_prompt?: string; cover_negative?: string; cover_overlay?: string }
export function loadSeries(): Record<'nvs' | 'freq', SeriesInfo> | undefined {
  try { return JSON.parse(readFileSync(join(process.cwd(), 'posts', 'series.json'), 'utf8')); } catch { return undefined; }
}
export function renderSeries(s?: SeriesInfo): string[] {
  if (!s) return [];
  const out = ['### Series copy', '', '**Facebook series title**', '', '```text', s.facebook_title, '```', '', '**Facebook blurb**', '', '```text', s.facebook_blurb, '```', ''];
  if (s.cover_prompt) out.push('**Cover image prompt**', '', '```text', s.cover_prompt, '```', '');
  if (s.cover_negative) out.push('**Negative prompt**', '', '```text', s.cover_negative, '```', '');
  if (s.cover_overlay) out.push('**Title overlay**', '', s.cover_overlay, '');
  return out;
}

/** The X reminder: every post not yet out that has no X copy, or no X date (owner's rule, Dec 22, 2026: don't forget X). */
export const missingX = (all: ReelPost[]) =>
  all.filter((p) => p.status !== 'posted' && Object.keys(p.schedule ?? {}).length > 0 && !(p.platforms?.x?.text && p.schedule?.x));

export function renderXReminder(all: ReelPost[]): string[] {
  const miss = missingX(all);
  if (!miss.length) return [];
  return [
    "## Don't forget X",
    '',
    'Every post also goes on X (@ndch_vision). These have dates on other platforms but no X post yet. Add `platforms.x.text` and `schedule.x`, then schedule it on X. How: `docs/X_PLAYBOOK.md`.',
    '',
    ...miss.map((p) => `- [ ] ${label(p)} · ${p.title} (${p.status}): ${p.platforms?.x?.text ? 'has copy, needs an X date' : 'needs X copy and a date'}`),
    '',
  ];
}

/**
 * One calendar across every series and platform: each dated `schedule` entry from now on, in order.
 * Release dates live only here and in the JSON; they are never posted (no cadence promises).
 */
export function renderCalendar(all: ReelPost[]): string[] {
  // No clock here: the kit is a checked-in file that CI compares byte for byte, so the calendar
  // may depend only on the JSON. A post leaves the calendar when its status is set to "posted".
  const rows = all.filter((p) => p.status !== 'posted').flatMap((p) =>
    Object.entries(p.schedule ?? {}).map(([plat, when]) => ({ t: Date.parse(when as string), when: when as string, plat: plat as Platform, p })),
  ).filter((r) => !Number.isNaN(r.t)).sort((a, b) => a.t - b.t);
  if (!rows.length) return [];
  return [
    '## Release calendar',
    '',
    'Every date in the JSON `schedule` fields of posts not yet marked `posted`, all series and platforms, Central time. Once a post is live everywhere, set its `status` to `posted` and it drops off. Check this against the live schedulers (Meta planner, YouTube Studio, TikTok Studio, LinkedIn, X) and fix the JSON when they differ.',
    '',
    '| When | Platform | Post | Status |',
    '| --- | --- | --- | --- |',
    ...rows.map((r) => `| ${fmtWhen(r.when)} | ${LABEL[r.plat]} | ${label(r.p)} · ${r.p.title} | ${r.p.status} |`),
    '',
  ];
}

export function renderKit(posts: ReelPost[], freq: ReelPost[] = [], series = loadSeries(), realms: ReelPost[] = [], artifacts: ReelPost[] = []): string {
  const head = [
    '# NDCH post kit',
    '',
    'Generated from `posts/reels/*.json` and `posts/series.json` by `npm run posts -- --write`. Edit the JSON, not this file.',
    '',
    ...renderXReminder([...posts, ...freq, ...realms, ...artifacts]),
    ...renderCalendar([...posts, ...freq, ...realms, ...artifacts]),
    ...renderSeries(series?.nvs),
    '| # | Reel | Status | YouTube | Location |',
    '| --- | --- | --- | --- | --- |',
    ...posts.map((p) => `| ${p.posting} | [${p.title}](#${p.posting}--${p.title.toLowerCase().replace(/ /g, '-')}) | ${p.status} | ${p.schedule?.youtube ? fmtWhen(p.schedule.youtube) : ''} | ${p.location?.name ?? ''} |`),
    '',
  ];
  const reels = head.join('\n') + '\n' + posts.map((p) => renderPost(p)).join('\n');
  return reels + renderFreq(freq, series) + renderRealms(realms) + renderArtifacts(artifacts);
}

/** Dreamforge artifacts: frequency-inspired stills for the Instagram grid, from posts/artifacts/*.json. */
function renderArtifacts(artifacts: ReelPost[]): string {
  if (!artifacts.length) return '';
  const head = [
    '',
    '# Dreamforge artifacts',
    '',
    'Still images for the Instagram grid (single or carousel), from `posts/artifacts/*.json`. Images live in `assets/artifacts/`.',
    '',
    '| # | Artifact | Status | Instagram | Location |',
    '| --- | --- | --- | --- | --- |',
    ...artifacts.map((p) => `| ${label(p)} | [${p.title}](#${label(p).toLowerCase().replace(/ /g, '-')}--${p.title.toLowerCase().replace(/ /g, '-')}) | ${p.status} | ${p.schedule?.instagram ? fmtWhen(p.schedule.instagram) : ''} | ${p.location?.name ?? ''} |`),
    '',
  ];
  return head.join('\n') + '\n' + artifacts.map((p) => renderPost(p)).join('\n');
}

/** The NDCH REALMS section: a 13-song series, one file per realm in posts/realms/. */
function renderRealms(realms: ReelPost[]): string {
  if (!realms.length) return '';
  const head = [
    '',
    '# NDCH REALMS',
    '',
    'A 13-song series, one realm per track, from `posts/realms/*.json`. Each track names its binaural bed (realms/README.md, Labeling).',
    '',
    '| # | Realm | Status | YouTube | Location |',
    '| --- | --- | --- | --- | --- |',
    ...realms.map((p) => `| ${label(p)} | [${p.title}](#${label(p).toLowerCase().replace(/ /g, '-')}--${p.title.toLowerCase().replace(/ /g, '-')}) | ${p.status} | ${p.schedule?.youtube ? fmtWhen(p.schedule.youtube) : ''} | ${p.location?.name ?? ''} |`),
    '',
  ];
  return head.join('\n') + '\n' + realms.map((p) => renderPost(p)).join('\n');
}

function renderFreq(freq: ReelPost[], series: ReturnType<typeof loadSeries>): string {
  if (!freq.length) return '';
  const fhead = [
    '',
    '# NDCH FREQ',
    '',
    'Affirmations set to sound, from `posts/freq/*.json`. The films show you how to see it; FREQ is what you tell yourself after.',
    '',
    ...renderSeries(series?.freq),
    '| # | Track | Status | YouTube | Location |',
    '| --- | --- | --- | --- | --- |',
    ...freq.map((p) => `| ${label(p)} | [${p.title}](#${label(p).toLowerCase().replace(/ /g, '-')}--${p.title.toLowerCase().replace(/ /g, '-')}) | ${p.status} | ${p.schedule?.youtube ? fmtWhen(p.schedule.youtube) : ''} | ${p.location?.name ?? ''} |`),
    '',
  ];
  return fhead.join('\n') + '\n' + freq.map((p) => renderPost(p)).join('\n');
}
