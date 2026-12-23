/**
 * Rule 43 (DIRECTION.md): every reel is directed after its clips exist, and no two neighbours the same way.
 *
 * Owner, 2026-12-22, on the 034 and 035 re-cuts: the strategy is right, but "I don't want this Reels to look
 * the exact same ... diversity in that relevant strategy is the key". So the method is fixed (one directing idea,
 * taken from the script, timed to its words) and the idea itself must change. Moves: scripts/direct.py.
 */

/** From engine 044 (posted 038). 034 to 036 are in the history so rotation starts from them. */
export const DIRECTING_FROM = 44;
/** A directing idea may not return until this many other reels have posted. */
export const SIGNATURE_GAP = 4;
/** Supporting moves two neighbouring reels may share. */
export const MAX_SHARED_MOVES = 2;
/** The signature is a peak, not a habit. Light-led ideas are the exception: the light is the camera. */
export const MAX_SIGNATURE_MOMENTS = 3;

export const SIGNATURES = {
  heartbeat: 'the frame swells like a pulse on the line about being alive',
  impact: 'cuts and force land on a physical hit, then the frame lets go',
  echo_light: 'the camera stays nearly still; each sound sends out light that shows the place',
  slow_break: 'one long unbroken approach, then a single hard change on the turn',
  reveal: 'starts on a detail nobody can place, and opens on the line that explains it',
  weight: 'the frame drops and settles with each step, lift or blow',
  sideways: 'the frame travels across, and the story moves the way it travels',
  unsteady: 'the horizon tilts while things are uncertain and levels on the turn',
  dying_light: 'a light struggles, fails or returns with the words',
  still_witness: 'the camera refuses to move at all, so one small motion in the frame is everything',
} as const;
export type Signature = keyof typeof SIGNATURES;

export const MOVES = ['step_in', 'creep', 'reveal', 'drift', 'pulse', 'weight', 'sway', 'flicker', 'echo_light', 'snap_wide', 'hold'] as const;
export type Move = (typeof MOVES)[number];

export interface DirectedReel { posting_number: string; title: string; signature: Signature; moves: Move[] }
interface Seed { reel_id: string; posting_number?: string | null; segments?: Record<string, { text: string }>; directing?: unknown }

export function directingApplies(reelId: string): boolean {
  const m = reelId.match(/^NDCH_(\d+)/);
  return m !== null && Number(m[1]) >= DIRECTING_FROM;
}

const plain = (s: string) => s.toLowerCase().replace(/[^\p{L}\p{N}' ]/gu, ' ').replace(/\s+/g, ' ').trim();

/** `history` holds every directed reel, any order. Empty result means it passes. */
export function directingProblems(seed: Seed, history: DirectedReel[]): string[] {
  if (!directingApplies(seed.reel_id)) return [];
  const d = seed.directing as { signature?: unknown; because?: unknown; moves?: unknown; moments?: unknown } | undefined;
  if (!d || typeof d !== 'object') return ['directing is required: { signature, because, moves, moments } (docs/DIRECTING.md)'];
  const out: string[] = [];
  const sig = d.signature as Signature;
  if (typeof sig !== 'string' || !Object.hasOwn(SIGNATURES, sig)) out.push(`directing.signature must be one of ${Object.keys(SIGNATURES).join(', ')}`);
  if (typeof d.because !== 'string' || d.because.trim().split(/\s+/).length < 6) out.push('directing.because must say which line or image in this script the idea comes from');
  const moves = Array.isArray(d.moves) ? (d.moves as Move[]) : [];
  if (!moves.length || moves.some((m) => !MOVES.includes(m)) || new Set(moves).size !== moves.length) out.push(`directing.moves must list each move once, from ${MOVES.join(', ')}`);
  const script = plain(Object.values(seed.segments ?? {}).map((s) => s.text).join(' '));
  const moments = Array.isArray(d.moments) ? (d.moments as { on?: unknown; what?: unknown }[]) : [];
  if (!moments.length) out.push('directing.moments must name the words the signature lands on');
  else if (moments.length > MAX_SIGNATURE_MOMENTS && sig !== 'echo_light') out.push(`directing.moments: ${moments.length} signature moments (max ${MAX_SIGNATURE_MOMENTS}); more than that is a gimmick`);
  for (const m of moments) {
    if (typeof m.on !== 'string' || !plain(m.on) || !script.includes(plain(m.on))) out.push(`directing.moments: "${String(m.on)}" is not in the script`);
    if (typeof m.what !== 'string' || !m.what.trim()) out.push('directing.moments: each needs "what" the viewer sees');
  }
  const n = Number(seed.posting_number);
  const before = history.filter((h) => Number(h.posting_number) < n).sort((a, b) => Number(b.posting_number) - Number(a.posting_number));
  const clash = before.find((h) => h.signature === sig && n - Number(h.posting_number) <= SIGNATURE_GAP);
  if (clash) out.push(`directing: ${sig} was the idea of ${clash.posting_number} ${clash.title}; it can return after ${SIGNATURE_GAP} other reels`);
  const last = before.find((h) => Number(h.posting_number) === n - 1);
  const shared = last ? moves.filter((m) => last.moves.includes(m)) : [];
  if (shared.length > MAX_SHARED_MOVES) out.push(`directing: shares ${shared.join(', ')} with ${last!.posting_number} ${last!.title} (max ${MAX_SHARED_MOVES})`);
  return out;
}

/** Ideas still open for a posting number, for planning. */
export function openSignatures(postingNumber: string, history: DirectedReel[]): Signature[] {
  const n = Number(postingNumber);
  const used = new Set(history.filter((h) => Number(h.posting_number) < n && n - Number(h.posting_number) <= SIGNATURE_GAP).map((h) => h.signature));
  return (Object.keys(SIGNATURES) as Signature[]).filter((s) => !used.has(s));
}
