/**
 * Out of credits: the free routes, hard-coded (docs/OUT_OF_CREDITS.md).
 *
 * Owner rule (2026-12-06): when Runway credits run out, the options are
 * written down in the hub, not rediscovered. Every Runway preflight failure
 * prints FREE_FALLBACK_HINT, and a stills plan converts to a free FLUX request
 * in one command (scripts/stills-to-free-gen.ts).
 */
import { castingViolation, selectStills, type StillsPlan } from './stills-plan.ts';

export const FREE_FALLBACK_HINT = [
  'Out of Runway credits? Free routes (docs/OUT_OF_CREDITS.md):',
  '  stills: ChatGPT project NDCH_IMAGE_AESTHETIC (best free quality; upload the master/face refs), or',
  '          FLUX.1-schnell on the free lane: npx tsx scripts/stills-to-free-gen.ts <plan> [clips], then push a free-gen/<name> branch',
  '  video:  Wan 2.2 image-to-video on the free lane (engine video-wan: 5 s, up to 832 px, 16 fps; upscale and interpolate after)',
  '  music:  Suno takes (Premier plan, already paid) or ACE-Step on the free lane (engine music-ace)',
].join('\n');

export interface FreeGenJob {
  name: string;
  engine: 'image-flux';
  takes: number;
  width: number;
  height: number;
  prompt: string;
}

export interface FreeGenRequest {
  id: string;
  note: string;
  jobs: FreeGenJob[];
}

/** FLUX.1-schnell frame sizes (multiples of 16) for each stills ratio. */
const FLUX_SIZE: Record<string, [number, number]> = {
  '1080:1920': [768, 1344],
  '720:1280': [768, 1344],
  '1920:1080': [1344, 768],
  '1280:720': [1344, 768],
};

/**
 * FLUX takes text only, so the @tag references a Runway still leans on are
 * dropped from the prompt ("the walkway of @master" -> "the walkway").
 * Continuity then rests on the words, so a plan can give `free_context`
 * (a sentence describing the room, added to every converted prompt) and any
 * still can give its own `free_prompt`.
 */
export function stripReferenceTags(prompt: string): string {
  return prompt
    .replace(/\s+(?:of|in|on|from|as|like|at)\s+@\w+/gi, '')
    .replace(/@\w+/g, '')
    .replace(/\s+([,.:;])/g, '$1')
    .replace(/\s{2,}/g, ' ')
    .trim();
}

export function stillsPlanToFreeGen(
  plan: StillsPlan & { free_context?: string; stills: (StillsPlan['stills'][number] & { free_prompt?: string })[] },
  clips?: string,
): FreeGenRequest {
  const [width, height] = FLUX_SIZE[plan.ratio] ?? [768, 1344];
  const picked = selectStills(plan, clips);
  const jobs = picked.map((s) => {
    const own = (s as { free_prompt?: string }).free_prompt;
    let prompt = own ?? stripReferenceTags(s.prompt);
    if (!own && plan.free_context && s.references?.length) prompt = `${plan.free_context} ${prompt}`;
    if (castingViolation(plan.reel_id, prompt)) {
      throw new Error(`clip ${s.clip}: the free prompt shows a person but lost the casting words; give it a free_prompt that names their complexion or heritage`);
    }
    return { name: `${plan.reel_id}_clip${String(s.clip).padStart(2, '0')}`, engine: 'image-flux' as const, takes: s.variants, width, height, prompt };
  });
  const id = `${plan.reel_id.toLowerCase().replace(/_/g, '-')}-flux${clips ? `-${clips.replace(/,/g, '-')}` : ''}`;
  return {
    id,
    note: `${plan.reel_id} stills on FLUX.1-schnell (free lane, no Runway credits), converted from its stills plan. Text only: references dropped, so check continuity against the master before approving.`,
    jobs,
  };
}
