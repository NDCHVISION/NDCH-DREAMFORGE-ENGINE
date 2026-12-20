/**
 * Rule 39 (DIRECTION.md): every reel has a story shape, mapped before the prompts.
 *
 * Kurt Vonnegut drew stories on a chalkboard: fortune on the vertical axis (good luck at
 * the top, ill luck at the bottom), time on the horizontal. Reagan et al. (EPJ Data Science
 * 5:31, 2016) tested the idea on 1,300+ novels and found six core arcs. NDCH adds Vonnegut's
 * own seventh, the flat Hamlet line: the viewer cannot tell good news from bad, which is the
 * Stoic move. See docs/STORY_SHAPES.md.
 *
 * Fortune here is a judgement written into the seed (beat_map), one value per segment,
 * -5 (worst) to +5 (best), for the person on screen or the viewer the line speaks to. It is
 * not motion energy: rule 35's peaks and valleys are how hard the picture moves, this is
 * how well things are going. A reel needs both.
 */

/** From engine 043 (posted 037), the next unmade reel when this rule landed. */
export const STORY_SHAPES_FROM = 43;

export const STORY_SHAPES = {
  rags_to_riches: 'rise',
  man_in_hole: 'fall-rise',
  cinderella: 'rise-fall-rise',
  hamlet: 'flat (reframed)',
  icarus: 'rise-fall',
  oedipus: 'fall-rise-fall',
  tragedy: 'fall',
} as const;

export type StoryShape = keyof typeof STORY_SHAPES;

/** Shapes that end lower than their last high. Allowed, but the seed must say why. */
const DARK_ENDINGS: ReadonlySet<StoryShape> = new Set(['icarus', 'oedipus', 'tragedy']);

export const BEAT_SEGMENTS = ['hook', 'build', 'pivot', 'resolution', 'mobius_close'] as const;
export type BeatSegment = (typeof BEAT_SEGMENTS)[number];

export interface Beat {
  /** -5 (worst) to +5 (best). */
  fortune: number;
  /** What happens to fortune in this beat, in a few plain words. */
  beat: string;
  /** How this beat joins the one before it (Parker and Stone): never "and then". Not on the hook. */
  link?: 'but' | 'therefore';
  /** Hamlet only: the beat where good news and bad news turn out to be the same thing. */
  reframe?: boolean;
}

export type BeatMap = Record<BeatSegment, Beat>;

/** Steps smaller than this are read as level, so a wobble is not a turn. */
const LEVEL = 1;
/** A curve whose whole range is this or less reads as flat. */
const FLAT_RANGE = 2;

export function storyShapesApply(reelId: string): boolean {
  const m = reelId.match(/^NDCH_(\d+)/);
  return m !== null && Number(m[1]) >= STORY_SHAPES_FROM;
}

export function isStoryShape(v: unknown): v is StoryShape {
  return typeof v === 'string' && Object.prototype.hasOwnProperty.call(STORY_SHAPES, v);
}

/** Reads a shape from fortune values in order. Returns 'complex' when it turns more than twice. */
export function classifyShape(values: number[]): StoryShape | 'complex' {
  const range = Math.max(...values) - Math.min(...values);
  if (range <= FLAT_RANGE) return 'hamlet';
  const moves: ('up' | 'down')[] = [];
  for (let i = 1; i < values.length; i++) {
    const d = values[i] - values[i - 1];
    if (Math.abs(d) < LEVEL) continue;
    const dir = d > 0 ? 'up' : 'down';
    if (moves[moves.length - 1] !== dir) moves.push(dir);
  }
  switch (moves.join('-')) {
    case 'up':
      return 'rags_to_riches';
    case 'down':
      return 'tragedy';
    case 'down-up':
      return 'man_in_hole';
    case 'up-down':
      return 'icarus';
    case 'up-down-up':
      return 'cinderella';
    case 'down-up-down':
      return 'oedipus';
    default:
      return 'complex';
  }
}

/** Rule 39, the seed itself. Empty means it passes. */
export function storyShapeProblems(seed: {
  reel_id: string;
  story_shape?: unknown;
  beat_map?: unknown;
  dark_end_reason?: unknown;
}): string[] {
  if (!storyShapesApply(seed.reel_id)) return [];
  const problems: string[] = [];
  const shape = seed.story_shape;
  if (!isStoryShape(shape)) {
    problems.push(`story_shape is required from engine 0${STORY_SHAPES_FROM}: one of ${Object.keys(STORY_SHAPES).join(', ')} (docs/STORY_SHAPES.md)`);
  }
  const map = seed.beat_map as Partial<BeatMap> | undefined;
  if (!map || typeof map !== 'object') {
    problems.push('beat_map is required: one beat per segment with fortune (-5 to +5), beat, and link ("but" or "therefore") after the hook');
    return problems;
  }
  const values: number[] = [];
  for (const id of BEAT_SEGMENTS) {
    const b = map[id];
    if (!b) {
      problems.push(`beat_map.${id} is missing`);
      continue;
    }
    if (typeof b.fortune !== 'number' || !Number.isFinite(b.fortune) || b.fortune < -5 || b.fortune > 5) {
      problems.push(`beat_map.${id}.fortune must be a number from -5 to +5`);
    } else {
      values.push(b.fortune);
    }
    if (typeof b.beat !== 'string' || !b.beat.trim()) problems.push(`beat_map.${id}.beat must say what happens`);
    else if (/\band then\b/i.test(b.beat)) problems.push(`beat_map.${id}: "and then" is a list, not a story; join beats with but or therefore`);
    if (id === 'hook') {
      if (b.link !== undefined) problems.push('beat_map.hook takes no link (nothing comes before it)');
    } else if (b.link !== 'but' && b.link !== 'therefore') {
      problems.push(`beat_map.${id}.link must be "but" or "therefore"`);
    }
  }
  if (problems.length || !isStoryShape(shape)) return problems;

  const read = classifyShape(values);
  if (read !== shape) {
    problems.push(
      `beat_map reads as ${read} (${values.join(', ')}), not ${shape}: fix the fortunes or the declared shape`,
    );
  }
  if (shape === 'hamlet' && !BEAT_SEGMENTS.some((id) => map[id]?.reframe === true)) {
    problems.push('a hamlet reel marks one beat reframe: true, where the viewer learns the "bad" news was neither good nor bad');
  }
  if (DARK_ENDINGS.has(shape) && (typeof seed.dark_end_reason !== 'string' || !seed.dark_end_reason.trim())) {
    problems.push(`${shape} ends low; NDCH ends on a move, so the seed gives dark_end_reason (what the viewer is handed instead)`);
  }
  return problems;
}

/**
 * Rule 39, rotation. `recent` is the shapes of the reels posted just before this one,
 * most recent first. The same shape twice in a row reads as the same reel; and no shape
 * more than twice in any five.
 */
export function shapeRotationProblems(shape: StoryShape, recent: (StoryShape | undefined)[]): string[] {
  const problems: string[] = [];
  if (recent[0] === shape) problems.push(`${shape} again: the reel posted just before is also ${shape}; pick another shape`);
  const window = [shape, ...recent.slice(0, 4)];
  const count = window.filter((s) => s === shape).length;
  if (count > 2) problems.push(`${shape} would be ${count} of the last 5 reels (cap is 2)`);
  return problems;
}

export interface ShapeHistoryEntry {
  posting_number: string;
  reel_id: string;
  title: string;
  shape: StoryShape;
  fortune: number[];
}

/**
 * Shapes of reels posted before `postingNumber`, most recent first. Seeds that declare
 * story_shape win; older reels come from config/story-shapes/history.json.
 */
export function recentShapes(
  postingNumber: string,
  history: ShapeHistoryEntry[],
  seeds: { posting_number?: string | null; story_shape?: unknown }[] = [],
  count = 4,
): (StoryShape | undefined)[] {
  const byNumber = new Map<number, StoryShape>();
  for (const h of history) byNumber.set(Number(h.posting_number), h.shape);
  for (const s of seeds) {
    if (typeof s.posting_number === 'string' && isStoryShape(s.story_shape)) {
      byNumber.set(Number(s.posting_number), s.story_shape);
    }
  }
  const n = Number(postingNumber);
  const out: (StoryShape | undefined)[] = [];
  for (let i = 1; i <= count; i++) out.push(byNumber.get(n - i));
  return out;
}
