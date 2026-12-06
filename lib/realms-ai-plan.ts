/**
 * REALMS AI picture: a batch of Runway image-to-video clips for a music video,
 * each starting from a reviewed first-frame still, with no voiceover and no
 * reel engine. The clips are downloaded and edited to the song outside Runway.
 *
 * File: realms/tracks/<NNN_NAME>/ai/<ID>_clips.json
 *   { "id": "REALMS_001_A", "model": "gen4_turbo", "ratio": "720:1280",
 *     "clips": [ { "clip": 1, "image": "realms/tracks/001_ABUNDANCE/ai/stills/s01.jpg",
 *                  "prompt": "motion only", "duration": 10, "seed": 123 } ] }
 *
 * Stills for these clips are made with scripts/runway-stills.ts from a stills
 * plan in the same folder (see lib/stills-plan.ts).
 */
export const AI_CLIP_MODELS = ['gen4_turbo', 'gen4.5'] as const;
export type AiClipModel = (typeof AI_CLIP_MODELS)[number];
/** Ratios Runway takes for these models: vertical and landscape. */
export const AI_CLIP_RATIOS = ['720:1280', '1280:720'] as const;
export const AI_CLIP_CREDITS_PER_SECOND: Record<AiClipModel, number> = { gen4_turbo: 5, 'gen4.5': 12 };
export const AI_CLIP_PROMPT_MAX_CHARS = 1000;
export const AI_CLIP_MAX_PER_PLAN = 24;
// REALMS tracks, and (since Dec 6, 2026) art reels: art/<name>/ai/ (e.g. THE ASCENT's figure clips)
const IMAGE_PATH = /^(realms\/tracks\/[0-9]{3}_[A-Z0-9_]+|art\/[a-z0-9_-]+)\/ai\/[A-Za-z0-9_./-]+\.(png|jpe?g)$/;

export interface AiClip {
  clip: number;
  image: string;
  prompt: string;
  duration: 5 | 10;
  seed?: number;
}

export interface AiClipPlan {
  id: string;
  model: AiClipModel;
  ratio: (typeof AI_CLIP_RATIOS)[number];
  clips: AiClip[];
}

export function parseAiClipPlan(raw: unknown): AiClipPlan {
  const p = raw as Partial<AiClipPlan>;
  if (!p || typeof p !== 'object') throw new Error('clip plan must be a JSON object');
  if (typeof p.id !== 'string' || !/^(REALMS_[0-9]{3}|ART)_[A-Za-z0-9_]+$/.test(p.id)) {
    throw new Error('clip plan: id must look like REALMS_001_A or ART_ASCENT');
  }
  if (!(AI_CLIP_MODELS as readonly string[]).includes(p.model as string)) {
    throw new Error(`clip plan: model must be one of ${AI_CLIP_MODELS.join(', ')}`);
  }
  if (!(AI_CLIP_RATIOS as readonly string[]).includes(p.ratio as string)) {
    throw new Error(`clip plan: ratio must be one of ${AI_CLIP_RATIOS.join(', ')}`);
  }
  if (!Array.isArray(p.clips) || p.clips.length === 0) throw new Error('clip plan: clips must be a non-empty array');
  if (p.clips.length > AI_CLIP_MAX_PER_PLAN) throw new Error(`clip plan: at most ${AI_CLIP_MAX_PER_PLAN} clips`);
  const seen = new Set<number>();
  for (const c of p.clips) {
    if (!Number.isInteger(c.clip) || c.clip < 1) throw new Error('clip plan: clip must be a positive integer');
    if (seen.has(c.clip)) throw new Error(`clip plan: clip ${c.clip} is listed twice`);
    seen.add(c.clip);
    if (typeof c.image !== 'string' || !IMAGE_PATH.test(c.image) || c.image.includes('..')) {
      throw new Error(`clip plan: clip ${c.clip} image must be realms/tracks/<NNN_NAME>/ai/ or art/<name>/ai/<file>.png|jpg`);
    }
    if (typeof c.prompt !== 'string' || !c.prompt.trim()) throw new Error(`clip plan: clip ${c.clip} prompt is empty`);
    if (c.prompt.length > AI_CLIP_PROMPT_MAX_CHARS) {
      throw new Error(`clip plan: clip ${c.clip} prompt is over ${AI_CLIP_PROMPT_MAX_CHARS} chars`);
    }
    if (c.duration !== 5 && c.duration !== 10) throw new Error(`clip plan: clip ${c.clip} duration must be 5 or 10`);
    if (c.seed !== undefined && (!Number.isInteger(c.seed) || c.seed < 0 || c.seed > 4294967295)) {
      throw new Error(`clip plan: clip ${c.clip} seed must be an integer 0-4294967295`);
    }
  }
  return p as AiClipPlan;
}

/** Clips picked by a selection like "2" or "1,3"; blank picks all. */
export function selectAiClips(plan: AiClipPlan, selection: string | undefined): AiClip[] {
  if (!selection || !selection.trim()) return plan.clips;
  const want = selection.split(',').map((s) => Number(s.trim()));
  const out = plan.clips.filter((c) => want.includes(c.clip));
  const missing = want.filter((n) => !plan.clips.some((c) => c.clip === n));
  if (missing.length) throw new Error(`clip plan: no clip ${missing.join(', ')}`);
  return out;
}

export function aiClipsCost(plan: AiClipPlan, clips: AiClip[]): number {
  return clips.reduce((sum, c) => sum + c.duration * AI_CLIP_CREDITS_PER_SECOND[plan.model], 0);
}

export function aiClipFileName(id: string, clip: number): string {
  return `${id}_clip${String(clip).padStart(2, '0')}.mp4`;
}
