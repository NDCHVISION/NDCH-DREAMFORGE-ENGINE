/**
 * Per-clip colour temperature (seed / spec field `clip_grade`).
 *
 *   "clip_grade": { "1": { "temperature": -0.5, "saturation": 0.92 } }
 *
 * temperature -1 (cool) … 1 (warm) shifts midtones and highlights toward blue or
 * amber; saturation 0.7-1.2 scales colour. Applied while each clip is conformed,
 * before transitions, so a dissolve blends the two grades. Origin: 036 RECEPTION,
 * where the cooler search makes the warm room at the end read as the reward.
 *
 * Finishing options (origin: 035 BACKWASH, built to make five sources read as one film):
 *   look       "ndch_gold": the house grade. Deeper blacks, green pulled out of the
 *              shadows, highlights pushed to gold. Use it on every clip of a reel.
 *   echo       0-1: the psychedelic multiple exposure. Two copies of the frame, shifted
 *              up and split into red/blue fringes, blended in lighten mode, so only bright
 *              crests, spray and light double; dark areas stay clean. A short light trail
 *              (lagfun) follows. 1 is the full effect.
 *   echo_top   0.2-1: confine the echo to the top part of the frame (feathered), so a
 *              figure lower in frame stays solid. 1 (default) is the whole frame.
 *   echo_mode  "shift" (default, above) or "radial": the copies are zoomed out from a
 *              point on the horizon instead of shifted up, softened and blended in screen
 *              mode, so the sky bursts into rays and the horizon stays single. Feathered
 *              to the sky by default (it ends just above echo_center). Origin: 035
 *              BACKWASH clip 2, where the shifted copies stacked a second horizon.
 *   echo_center 0.05-0.95: the horizon's height as a fraction of the frame (radial only;
 *              default 0.5). Measure it: a wrong centre doubles the horizon again.
 *   grain      0-1: moving film grain. sharpen 0-1: unsharp mask, for upscaled free-lane
 *              clips. vignette true: soft corner fall-off.
 */
export interface ClipGrade {
  temperature?: number;
  saturation?: number;
  look?: 'ndch_gold';
  echo?: number;
  echoTop?: number;
  echoMode?: 'shift' | 'radial';
  echoCenter?: number;
  grain?: number;
  sharpen?: number;
  vignette?: boolean;
  exposure?: number;
  contrast?: number;
}

const KEYS = ['temperature', 'saturation', 'look', 'echo', 'echo_top', 'echo_mode', 'echo_center', 'grain', 'sharpen', 'vignette', 'exposure', 'contrast'];
const unit = (v: unknown) => typeof v === 'number' && v >= 0 && v <= 1;

export function resolveClipGrade(raw: unknown, clipCount: number): Map<number, ClipGrade> {
  const out = new Map<number, ClipGrade>();
  if (raw === undefined || raw === null) return out;
  if (typeof raw !== 'object' || Array.isArray(raw)) throw new Error('clip_grade must be an object');
  for (const [k, v] of Object.entries(raw as Record<string, unknown>)) {
    const n = Number(k);
    if (!Number.isInteger(n) || n < 1 || n > clipCount) throw new Error(`clip_grade: clip ${k} out of range 1-${clipCount}`);
    if (!v || typeof v !== 'object' || Array.isArray(v)) throw new Error(`clip_grade: clip ${k} must be an object`);
    const g = v as Record<string, unknown>;
    const unknown = Object.keys(g).filter((x) => !KEYS.includes(x));
    if (unknown.length) throw new Error(`clip_grade: clip ${k}: unknown key(s): ${unknown.join(', ')}`);
    if (g.temperature !== undefined && (typeof g.temperature !== 'number' || g.temperature < -1 || g.temperature > 1))
      throw new Error(`clip_grade: clip ${k} temperature must be -1 to 1`);
    if (g.saturation !== undefined && (typeof g.saturation !== 'number' || g.saturation < 0.7 || g.saturation > 1.2))
      throw new Error(`clip_grade: clip ${k} saturation must be 0.7 to 1.2`);
    if (g.look !== undefined && g.look !== 'ndch_gold') throw new Error(`clip_grade: clip ${k} look must be "ndch_gold"`);
    for (const key of ['echo', 'grain', 'sharpen'] as const) {
      if (g[key] !== undefined && !unit(g[key])) throw new Error(`clip_grade: clip ${k} ${key} must be 0 to 1`);
    }
    if (g.echo_top !== undefined && (typeof g.echo_top !== 'number' || g.echo_top < 0.2 || g.echo_top > 1))
      throw new Error(`clip_grade: clip ${k} echo_top must be 0.2 to 1`);
    if (g.echo_top !== undefined && g.echo === undefined) throw new Error(`clip_grade: clip ${k} echo_top needs echo`);
    if (g.echo_mode !== undefined && g.echo_mode !== 'shift' && g.echo_mode !== 'radial')
      throw new Error(`clip_grade: clip ${k} echo_mode must be "shift" or "radial"`);
    if (g.echo_center !== undefined && (typeof g.echo_center !== 'number' || g.echo_center < 0.05 || g.echo_center > 0.95))
      throw new Error(`clip_grade: clip ${k} echo_center must be 0.05 to 0.95`);
    if ((g.echo_mode !== undefined || g.echo_center !== undefined) && g.echo === undefined)
      throw new Error(`clip_grade: clip ${k} echo_mode/echo_center need echo`);
    if (g.echo_center !== undefined && g.echo_mode !== 'radial') throw new Error(`clip_grade: clip ${k} echo_center needs echo_mode "radial"`);
    if (g.exposure !== undefined && (typeof g.exposure !== 'number' || g.exposure < -0.5 || g.exposure > 0.5))
      throw new Error(`clip_grade: clip ${k} exposure must be -0.5 to 0.5`);
    if (g.contrast !== undefined && (typeof g.contrast !== 'number' || g.contrast < 0.7 || g.contrast > 1.3))
      throw new Error(`clip_grade: clip ${k} contrast must be 0.7 to 1.3`);
    if (g.vignette !== undefined && typeof g.vignette !== 'boolean') throw new Error(`clip_grade: clip ${k} vignette must be true or false`);
    out.set(n, {
      temperature: g.temperature as number | undefined,
      saturation: g.saturation as number | undefined,
      look: g.look as 'ndch_gold' | undefined,
      echo: g.echo as number | undefined,
      echoTop: g.echo_top as number | undefined,
      echoMode: g.echo_mode as 'shift' | 'radial' | undefined,
      echoCenter: g.echo_center as number | undefined,
      grain: g.grain as number | undefined,
      sharpen: g.sharpen as number | undefined,
      vignette: g.vignette as boolean | undefined,
      exposure: g.exposure as number | undefined,
      contrast: g.contrast as number | undefined,
    });
  }
  return out;
}

/** ffmpeg filter for one clip's grade ('' when neutral). */
export function clipGradeFilter(g: ClipGrade | undefined): string {
  if (!g) return '';
  const parts: string[] = [];
  const t = g.temperature ?? 0;
  if (t) {
    const s = (x: number) => (Math.round(x * 1000) / 1000).toString();
    // At full strength: about ±8% red/blue in midtones, ±6% in highlights.
    parts.push(`colorbalance=rm=${s(0.08 * t)}:bm=${s(-0.08 * t)}:rh=${s(0.06 * t)}:bh=${s(-0.06 * t)}`);
  }
  if (g.saturation !== undefined && g.saturation !== 1) parts.push(`eq=saturation=${g.saturation}`);
  if (g.look === 'ndch_gold') parts.push(NDCH_GOLD);
  if (g.exposure || (g.contrast !== undefined && g.contrast !== 1)) {
    // exposure lifts or lowers the midtones (gamma) with a touch of level; contrast
    // scales around mid-grey. Applied after the look so it trims the finished grade.
    const e = g.exposure ?? 0;
    parts.push(`eq=contrast=${r2(g.contrast ?? 1)}:gamma=${r2(1 + 1.2 * e)}:brightness=${r2(0.03 * e)}`);
  }
  if (g.echo && g.echoMode === 'radial') parts.push(radialEchoFilter(g.echo, g.echoCenter ?? 0.5, g.echoTop));
  else if (g.echo) parts.push(echoFilter(g.echo, g.echoTop ?? 1));
  if (g.sharpen) parts.push(`unsharp=5:5:${r2(g.sharpen)}`);
  if (g.grain) parts.push(`noise=alls=${Math.round(10 * g.grain)}:allf=t`);
  if (g.vignette) parts.push('vignette=angle=PI/5');
  return parts.join(',');
}

const r2 = (x: number) => (Math.round(x * 100) / 100).toString();

/** The house grade: deeper blacks, green out of the shadows, gold highlights. */
export const NDCH_GOLD =
  'eq=contrast=1.14:brightness=-0.03:saturation=0.86:gamma=0.96,' +
  'colorbalance=rs=-0.02:gs=-0.05:bs=0.02:rm=0.04:gm=-0.03:bm=-0.03:rh=0.12:gh=0.05:bh=-0.12';

/**
 * Multiple-exposure echo. A filtergraph with internal labels and one input and one
 * output, so it can follow other filters in a -vf chain and be followed by more.
 */
export function echoFilter(strength: number, top = 1): string {
  return maskTop(shiftStack(strength), top, 0.12);
}

function shiftStack(strength: number): string {
  const o1 = r2(0.5 * strength);
  const o2 = r2(0.3 * strength);
  const decay = r2(0.9 + 0.04 * strength);
  const stack =
    `split=3[eo][e1][e2];` +
    `[e1]crop=iw:ih-72:0:72,pad=iw:ih+72:0:0,rgbashift=rh=-6:bh=6[es1];` +
    `[e2]crop=iw:ih-144:0:144,pad=iw:ih+144:0:0,rgbashift=rh=-11:bh=11[es2];` +
    `[eo][es1]blend=all_mode=lighten:all_opacity=${o1}[et];` +
    `[et][es2]blend=all_mode=lighten:all_opacity=${o2},lagfun=decay=${decay}`;
  return stack;
}

/**
 * Radial echo: two copies zoomed 5% and 11% about (centre, horizon), blurred a little
 * and scaled back to the frame size, blended in screen mode. Because the zoom is centred
 * on the horizon, every copy's horizon lands on the real one: rays, not a second line.
 * Masked to the sky (ending just above the horizon) unless echo_top says otherwise.
 */
export function radialEchoFilter(strength: number, center: number, top?: number): string {
  const r3 = (x: number) => (Math.round(x * 1000) / 1000).toString();
  const o1 = r2(0.5 * strength);
  const o2 = r2(0.32 * strength);
  const decay = r2(0.88 + 0.04 * strength);
  const copy = (zoom: number, blur: number, fringe: number) =>
    `crop=w=iw/${zoom}:h=ih/${zoom}:x=(iw-ow)/2:y=${r3(center)}*(ih-oh),gblur=sigma=${blur},rgbashift=rh=-${fringe}:bh=${fringe}`;
  const stack =
    `split=3[ro][r1][r2];` +
    `[r1]${copy(1.05, 1.5, 3)}[r1c];[r1c][ro]scale2ref=w=iw:h=ih[rs1][ro1];` +
    `[r2]${copy(1.11, 3, 6)}[r2c];[r2c][ro1]scale2ref=w=iw:h=ih[rs2][ro2];` +
    `[ro2][rs1]blend=all_mode=screen:all_opacity=${o1}[rt];` +
    `[rt][rs2]blend=all_mode=screen:all_opacity=${o2},lagfun=decay=${decay}`;
  return maskTop(stack, top ?? Math.max(0.06, center - 0.005), 0.055);
}

/** Confine an effect stack to the top `top` of the frame, feathered over `feather`. */
function maskTop(stack: string, top: number, feather: number): string {
  if (top >= 1) return stack;
  return (
    `split=2[ebase][efx];[efx]${stack},format=rgba,` +
    `geq=r='r(X,Y)':g='g(X,Y)':b='b(X,Y)':a='255*clip((${r2(top)}*H-Y)/(${feather}*H),0,1)'[emask];` +
    `[ebase]format=rgba[eb2];[eb2][emask]overlay=0:0,format=yuv420p`
  );
}
