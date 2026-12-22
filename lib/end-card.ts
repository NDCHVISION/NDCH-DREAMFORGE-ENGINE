/**
 * End card (seed field `end_card`): a HyperFrames end scene added to every express reel after
 * the final mix (first used on 031 SAME IRON). Over the closing moments a scrim darkens the upper
 * frame (hiding the burned-in end title, which stays as the fallback if the card cannot render),
 * then "<posting no.> / <TITLE> / gold rule / <LINE>" comes up in Cormorant, the reel's last frame
 * holds 2 s so the line can be read, and everything clears before the end so the loop stays clean.
 *
 *   "end_card": { "line": "YOU ARE THE HAND" }   // optional; or `false` to go without
 *
 * end_card.hold_clip (a repo .mp4 of at least 2 s) plays under the card instead of the still, for an ending that keeps
 * moving. It must start where the reel's last clip stops and land on frame one (037 MAYBE; art/maybe/living_ending).
 *
 * line defaults to the last sentence of the seed's quote when that is 5 words or fewer
 * ("You are not the metal. You are the hand." -> "YOU ARE THE HAND"); otherwise no line.
 */

export interface EndCard {
  number: string;
  title: string;
  line: string;
  /** Repo path of a clip that plays through the hold in place of the held last frame. */
  holdClip?: string;
}

export const END_CARD_HOLD_SECS = 2;
/** The card starts this long before the reel's own end (inside its end tail). */
export const END_CARD_LEAD_SECS = 1.6;
/** The held frame eases back from its slow push to 100% over the last this-many seconds, ending on the reel's true last frame. */
export const END_CARD_SETTLE_SECS = 0.7;

const KEYS = new Set(['line', 'number', 'title', 'hold_clip']);

export function lineFromQuote(quote: unknown): string {
  if (typeof quote !== 'string') return '';
  const sentences = quote.split(/(?<=[.!?])\s+/).map((s) => s.trim()).filter(Boolean);
  const last = (sentences[sentences.length - 1] ?? '').replace(/[.!?…]+$/, '').trim();
  if (!last || last.split(/\s+/).length > 5) return '';
  return last.toUpperCase();
}

function text(v: unknown, name: string, max: number): string {
  if (typeof v !== 'string') throw new Error(`end_card.${name} must be a string`);
  const t = v.trim();
  if (t.length > max) throw new Error(`end_card.${name} must be at most ${max} characters`);
  if (/[<>{}\\]/.test(t)) throw new Error(`end_card.${name} must not contain < > { } or \\`);
  return t;
}

/** The end card for a seed, or null when the seed says `end_card: false` or has no title. */
export function resolveEndCard(seed: Record<string, unknown>): EndCard | null {
  const raw = seed.end_card;
  if (raw === false) return null;
  if (raw !== undefined && (typeof raw !== 'object' || raw === null || Array.isArray(raw))) throw new Error('end_card must be an object or false');
  const r = (raw ?? {}) as Record<string, unknown>;
  const unknown = Object.keys(r).filter((k) => !KEYS.has(k));
  if (unknown.length) throw new Error(`end_card: unknown key(s): ${unknown.join(', ')}`);
  const title = text(r.title ?? seed.episode_name ?? '', 'title', 24).toUpperCase();
  if (!title) return null;
  const number = text(r.number ?? seed.posting_number ?? '', 'number', 8);
  const line = r.line !== undefined ? text(r.line, 'line', 32).toUpperCase() : lineFromQuote(seed.quote);
  if (r.hold_clip === undefined) return { number, title, line };
  const holdClip = text(r.hold_clip, 'hold_clip', 200);
  if (!holdClip.endsWith('.mp4') || holdClip.startsWith('/') || holdClip.split('/').includes('..')) {
    throw new Error('end_card.hold_clip must be an .mp4 path inside the repo');
  }
  return { number, title, line, holdClip };
}

const esc = (s: string) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');

/** Fill the HyperFrames template for a reel of `reelSecs` seconds. */
export function fillEndCardTemplate(html: string, card: EndCard, reelSecs: number): string {
  const r1 = (n: number) => (Math.round(n * 1000) / 1000).toString();
  const start = Math.max(0, reelSecs - END_CARD_LEAD_SECS);
  const total = reelSecs + END_CARD_HOLD_SECS;
  const vals: Record<string, string> = {
    NUMBER: esc(card.number),
    TITLE: esc(card.title),
    LINE: esc(card.line),
    LINE_DISPLAY: card.line ? 'block' : 'none',
    REEL: r1(reelSecs),
    TOTAL: r1(total),
    HOLD: r1(END_CARD_HOLD_SECS),
    // A moving hold carries its own push, so the template's push is for the still only.
    HOLD_SCALE: card.holdClip ? '1.0' : '1.03',
    HOLD_MEDIA: card.holdClip
      ? `<video id="hold" class="clip" src="assets/hold.mp4" muted data-start="${r1(reelSecs)}" data-duration="${r1(END_CARD_HOLD_SECS)}" data-media-start="0" data-track-index="0"></video>`
      : `<img id="hold" class="clip" src="assets/last_frame.png" data-start="${r1(reelSecs)}" data-duration="${r1(END_CARD_HOLD_SECS)}" data-track-index="0" />`,
    SCRIM_IN: r1(start),
    SCRIM_DUR: r1(total - start),
    CARD_IN: r1(start + 0.1),
    CARD_DUR: r1(total - start - 0.1),
    NO_IN: r1(start + 0.2),
    WORD_IN: r1(start + 0.25),
    RULE_IN: r1(start + 0.65),
    LINE_IN: r1(start + 0.8),
    OUT: r1(total - 0.75),
    SCRIM_OUT: r1(total - 0.7),
    HOLD_PUSH: r1(END_CARD_HOLD_SECS - END_CARD_SETTLE_SECS),
    HOLD_SETTLE: r1(END_CARD_SETTLE_SECS - 0.05),
    HOLD_SETTLE_IN: r1(total - END_CARD_SETTLE_SECS),
  };
  return html.replace(/\{\{([A-Z_]+)\}\}/g, (m, k: string) => {
    if (!(k in vals)) throw new Error(`end card template: unknown placeholder ${m}`);
    return vals[k];
  });
}
