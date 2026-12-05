/**
 * Production rules learned on 033 BEARING (owner asked for them to be hard-coded,
 * 2026-10-26). Binding from PRODUCTION_RULES_FROM on; earlier reels keep the plans
 * they were made with.
 *
 * 1. Budget the whole reel before generating any of it. BEARING ran out of Runway
 *    credits halfway and ended with shortened takes and a still in place of a clip.
 *    From 037, every video run checks the balance against the cost of every clip
 *    still to be made, even when it is only generating one or two of them
 *    (ONLY_CLIPS). Set ALLOW_PARTIAL_BUDGET=1 to override for a single run.
 *
 * 2. One room, one master. BEARING's stills were generated separately, so the
 *    table, the crack and the lantern changed between shots, and an old still used
 *    as a framing reference pulled a hand back to the wrong skin tone. From 037,
 *    every still in a stills plan references the reel's own master plate
 *    (reels/express/stills/refs/NDCH_<nnn>_*.png|jpg), and may reference only that
 *    reel's own refs and approved stills, never another reel's.
 *
 * Numbers: every "037" here is the engine number in the seed's reel_id. Engine
 * seeds 023-028 were written but never produced, so from 029 AXIOM the engine
 * number runs 6 ahead of the posted one: engine 037 posts as 031, the first reel
 * after 030 RECEPTION. docs/NUMBERING.md has the full table.
 *
 * 3. The camera moves with intent (CAMERA.md, owner asked 2026-11-30). In 036
 *    RECEPTION three of five clips were held shots, so the frame only moved when
 *    the subject did. From 037, every clip visual names its camera (a move, or a
 *    lock), and a reel holds the camera still in at most one clip.
 *
 * 4. Directed before frame one (DIRECTION.md, owner asked 2026-12-03). A prompt that
 *    leaves movement and light unsaid gets the model's safest guess: one steady speed,
 *    flat default light, nothing that reads as weight. From engine 038 (posted 032),
 *    every clip visual names its light (a source or quality) and the shape of its
 *    movement: an ease, a pull-back before the action, or parts that keep moving after
 *    the body stops (Thomas & Johnston, The Illusion of Life, 1981). 037 SAME IRON was
 *    drafted before the rule and keeps its plan.
 */

export const PRODUCTION_RULES_FROM = 37;

/**
 * The public number printed on a reel's cover and in its post (docs/NUMBERING.md).
 * From 037 every seed states it, so the engine number and the posted number can't
 * drift apart silently again.
 */
export function postingNumberProblems(reelId: string, postingNumber: unknown): string[] {
  if (!rulesApply(reelId)) return [];
  if (typeof postingNumber === 'string' && /^\d{3}$/.test(postingNumber)) return [];
  return [
    'posting_number is required from engine 037 on: the public number on the cover, as three digits ' +
      '(engine 037 posts as "031"; see docs/NUMBERING.md)',
  ];
}

export function reelNumberOf(reelId: string): number | undefined {
  const m = reelId.match(/^NDCH_(\d+)/);
  return m ? Number(m[1]) : undefined;
}

export function rulesApply(reelId: string): boolean {
  const n = reelNumberOf(reelId);
  return n !== undefined && n >= PRODUCTION_RULES_FROM;
}

/** Rule 1: the cost the credit preflight must cover. */
export function preflightBudget(
  reelId: string,
  runCost: number,
  remainingReelCost: number,
  allowPartial = false,
): { cost: number; scope: 'run' | 'reel' } {
  if (!rulesApply(reelId) || allowPartial || remainingReelCost <= runCost) return { cost: runCost, scope: 'run' };
  return { cost: remainingReelCost, scope: 'reel' };
}

/** Rule 2: problems with a still's references (empty means it passes). */
export function continuityProblems(reelId: string, clip: number, refs: { path: string }[]): string[] {
  if (!rulesApply(reelId)) return [];
  const id = reelId.match(/^NDCH_\d+/)![0];
  const masterRe = new RegExp(`^reels/express/stills/refs/${id}_[^/]+\\.(png|jpe?g)$`, 'i');
  const ownRe = new RegExp(`^reels/express/stills/(refs|approved)/${id}_[^/]+\\.(png|jpe?g)$`, 'i');
  const problems: string[] = [];
  if (!refs.some((r) => masterRe.test(r.path))) {
    problems.push(`clip ${clip} must reference the reel's master plate (reels/express/stills/refs/${id}_*.png|jpg) so every shot shares one room`);
  }
  for (const r of refs) {
    if (!ownRe.test(r.path)) {
      problems.push(`clip ${clip} references ${r.path}; use only ${id}'s own refs and approved stills (another reel's picture carries its look and cast)`);
    }
  }
  return problems;
}

/** Rule 3: words that name what the camera does in a clip prompt. */
const CAMERA_NAMED =
  /\b(camera|dolly|push(?:es|ing)?[- ]in|pull(?:s|ing)?[- ]back|truck(?:s|ing)?|orbit(?:s|ing)?|arc(?:s|ing)?|crane(?:s|ing)?|pedestal|tilt(?:s|ing)?|pan(?:s|ning)?|rack focus|tracking shot|handheld|steadicam|locked[- ]off|tripod)\b/i;
/** Rule 3: a camera that does not move. */
const CAMERA_HELD =
  /\b(locked(?:[- ]off)? camera|camera (?:is |stays |remains )?(?:locked|still|static|motionless)|camera holds(?: still)?|static (?:camera|shot)|locked[- ]off|on a tripod)\b/i;

/** Rule 3: problems with the camera across a reel's clip visuals (empty means it passes). */
export function cameraProblems(reelId: string, visuals: { id: string; text: string }[]): string[] {
  if (!rulesApply(reelId)) return [];
  const problems: string[] = [];
  const held: string[] = [];
  for (const v of visuals) {
    if (!CAMERA_NAMED.test(v.text)) {
      problems.push(`${v.id} doesn't say what the camera does; name one move (push-in, arc, truck, crane, pull-back, rack focus) or the reel's one locked shot (CAMERA.md)`);
    }
    if (CAMERA_HELD.test(v.text)) held.push(v.id);
  }
  if (held.length > 1) {
    problems.push(`the camera is held still in ${held.length} clips (${held.join(', ')}); keep at most one held shot and give the others a move (CAMERA.md)`);
  }
  return problems;
}

/** Rule 4 starts one reel later than rules 1-3, so the 037 SAME IRON draft keeps its plan. */
export const DIRECTION_RULES_FROM = 38;

export function directionApplies(reelId: string): boolean {
  const n = reelNumberOf(reelId);
  return n !== undefined && n >= DIRECTION_RULES_FROM;
}

/** Rule 4: words that name where the light comes from or what it does. */
const LIGHT_NAMED =
  /\b(light|lit|glow(?:s|ing)?|sun(?:light|rise|set)?|window|doorway light|lamp|lantern|candle|torch|fire(?:light)?|flame|ember|backlit|rim[- ]lit|rim light|silhouette[ds]?|shadow(?:s)?|god ?rays?|shaft of|haze|moonlight|dawn|dusk)\b/i;

/**
 * Rule 4: words that give movement a shape instead of one steady speed.
 * Ease: starts slow or settles. Anticipation: draws back before the action.
 * Follow-through / overlap: parts keep moving after the body stops.
 */
const MOTION_SHAPED =
  /\b(eas(?:e|es|ing) (?:in|out|into|to)|settl(?:e|es|ing)|comes? to rest|slows? to (?:a )?(?:stop|rest|stillness)|gather(?:s|ing)? (?:speed|itself|herself|himself)|accelerat(?:e|es|ing)|decelerat(?:e|es|ing)|draws? back|pulls? back before|lean(?:s|ing)? back before|coil(?:s|ing)?|wind(?:s|ing)? up|winds? back|crouch(?:es|ing)? before|before (?:it|she|he|they) (?:lunges?|springs?|strikes?|jumps?|leaps?|swings?|rises?|turns?)|trail(?:s|ing)?|keeps? (?:swaying|moving|drifting|rippling|swinging|falling)|still (?:swaying|moving|drifting|rippling|swinging|settling|falling)|ripple(?:s|ing)? (?:out|outward|after)|follow[- ]through|overlapping|a beat later|lag(?:s|ging)? behind|sway(?:s|ing)? (?:on|after))\b/i;

/** Rule 4: problems with light and movement across a reel's clip visuals (empty means it passes). */
export function directionProblems(reelId: string, visuals: { id: string; text: string }[]): string[] {
  if (!directionApplies(reelId)) return [];
  const problems: string[] = [];
  for (const v of visuals) {
    if (!LIGHT_NAMED.test(v.text)) {
      problems.push(`${v.id} doesn't say where the light comes from; name one motivated source or quality (a high window, low sun, the forge's glow, rim light) (DIRECTION.md)`);
    }
    if (!MOTION_SHAPED.test(v.text)) {
      problems.push(
        `${v.id} doesn't shape its movement, so the model will move it at one steady speed; ` +
          'say how it eases in or settles, what it draws back from before it acts, or what keeps moving after it stops (DIRECTION.md)',
      );
    }
  }
  return problems;
}

/** Rule 5 (DIRECTION.md): no dancing, no soft poses. Run on shot descriptions and prompts. */
const PRESENCE_BANNED: [RegExp, string][] = [
  [/\b(danc\w*|sway(s|ing)?|bounc(e|es|ing) to|groov(e|es|ing) to|shimm(y|ies|ying)|twirl\w*|vogu\w*)\b/i, 'dancing'],
  [/\bmov(es|ing) (his|her|their) (body|hips) to the (beat|music)\b/i, 'moving the body to the beat'],
  [/\bhands? (rest(ing)? )?on (his|her|their|the) (head|chest|heart|hips)\b/i, 'a soft pose (hands on head, chest or hips)'],
  [/\b(hugs?|hugging|holds?|holding|embrac(e|es|ing)) (himself|herself|themselves)\b/i, 'holding himself'],
  [/\bself[- ]?(hug|embrace)\w*/i, 'holding himself'],
  [/\barms (flung |thrown |spread |open )?wide\b/i, 'arms flung wide'],
  [/\bhead (thrown|tipped) back\b/i, 'head thrown back'],
  [/\b(gaz(e|es|ing)|look(s|ing)?) up (in|with) (rapture|ecstasy|bliss)\b/i, 'gazing up in rapture'],
];

export function presenceProblems(shots: { id: string; text: string }[]): string[] {
  const problems: string[] = [];
  for (const s of shots) {
    for (const [re, what] of PRESENCE_BANNED) {
      if (re.test(s.text)) {
        problems.push(`${s.id} has ${what}; people move with purpose, never dance or pose soft (DIRECTION.md rule 5)`);
      }
    }
  }
  return problems;
}

/** The rows of a treatment's "## Shots" table, for presenceProblems. */
export function treatmentShots(markdown: string): { id: string; text: string }[] {
  const start = markdown.search(/^## Shots\s*$/m);
  if (start < 0) return [];
  const rest = markdown.slice(start).split('\n').slice(1);
  const end = rest.findIndex((l) => l.startsWith('## '));
  return (end < 0 ? rest : rest.slice(0, end))
    .filter((l) => l.startsWith('|') && !/^\|\s*-/.test(l) && !/^\|\s*#\s*\|/.test(l))
    .map((l, i) => ({ id: `shot ${l.split('|')[1]?.trim() || i + 1}`, text: l }));
}
