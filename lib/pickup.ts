/**
 * Pickup lane (DIRECTION.md rule 41, docs/PICKUP_LANE.md).
 *
 * When one beat of a finished cut is wrong (a reveal lands early, a hand glitches, a face drifts),
 * the reel is not regenerated. Only the broken stretch is replaced:
 *
 *   1. plan:   pull the frame just before the beat and the frame just after it from the cut;
 *   2. make:   generate a short clip that starts on the first frame (and, where the model allows,
 *              ends on the second), by the cheapest route that holds the look;
 *   3. splice: lay the clip over the broken stretch with short cross-blends at both joins, and keep
 *              the cut's own audio untouched, so voice, music and the loop seam do not move;
 *   4. check:  the result is the same length, the audio stream is the same, and both joins match.
 *
 * The window, with B = blend seconds:
 *
 *   cut     ...head.........|in-B ==== in ######## out ==== out+B|.........tail...
 *   pickup                  |0 ....................................needed|
 *
 *   [in-B, in]   head fades into the pickup
 *   [in, out]    the pickup alone (the broken beat is fully covered)
 *   [out, out+B] the pickup fades into the tail
 *
 * So the pickup must start on the cut's frame at in-B and end on its frame at out+B, and it must be
 * `needed` = (out - in) + 2B seconds long.
 */
import { execFileSync, spawnSync } from 'node:child_process';
import { mkdtempSync, readFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

/** Longer than this is a new shot, not a pickup: rebuild the clip through the normal plan. */
export const PICKUP_MAX_GAP_SECS = 6;
/** Frames blended at each join by default (0 = hard cut, allowed when the join sits on a cut). */
export const PICKUP_DEFAULT_BLEND_FRAMES = 4;
/** A join whose two sides match below this reads as a jump; regenerate or move the window. */
export const PICKUP_MIN_JOIN_SSIM = 0.7;
/** Retiming a pickup beyond this range shows (motion goes rubbery or jerky). */
export const PICKUP_SPEED_RANGE: [number, number] = [0.8, 1.25];
/** Runway gen4.5 credits a second (docs/OUT_OF_CREDITS.md). */
export const RUNWAY_GEN45_CREDITS_PER_SEC = 12;

export interface PickupWindowInput {
  /** Start of the broken beat in the cut, seconds. */
  inSecs: number;
  /** End of the broken beat in the cut, seconds. */
  outSecs: number;
  /** The cut's frame rate. */
  fps: number;
  /** The cut's length, seconds. */
  durationSecs: number;
  /** Frames blended at each join. */
  blendFrames?: number;
}

export interface PickupWindow {
  inSecs: number;
  outSecs: number;
  fps: number;
  durationSecs: number;
  blendFrames: number;
  blendSecs: number;
  /** Where the pickup's first frame sits in the cut (in - B). */
  startSecs: number;
  /** Where the pickup's last frame sits in the cut (out + B). */
  endSecs: number;
  /** The pickup length the splice uses: (out - in) + 2B. */
  neededSecs: number;
}

const r3 = (n: number) => Math.round(n * 1000) / 1000;

export function resolvePickupWindow(i: PickupWindowInput): PickupWindow {
  const blendFrames = i.blendFrames ?? PICKUP_DEFAULT_BLEND_FRAMES;
  if (!(i.fps > 0)) throw new Error('pickup: fps must be positive');
  if (!Number.isInteger(blendFrames) || blendFrames < 0) throw new Error('pickup: blend frames must be a whole number, 0 or more');
  if (!(i.outSecs > i.inSecs)) throw new Error('pickup: the beat must end after it starts (out > in)');
  const gap = i.outSecs - i.inSecs;
  if (gap < 1 / i.fps) throw new Error('pickup: the beat is shorter than one frame');
  if (gap > PICKUP_MAX_GAP_SECS) {
    throw new Error(`pickup: ${gap.toFixed(2)} s is a new shot, not a pickup (limit ${PICKUP_MAX_GAP_SECS} s); rebuild the clip through the stills and i2v plan`);
  }
  const blendSecs = blendFrames / i.fps;
  const startSecs = i.inSecs - blendSecs;
  const endSecs = i.outSecs + blendSecs;
  if (startSecs < 0) throw new Error('pickup: the blend runs past the start of the cut; move the beat or use fewer blend frames');
  if (endSecs > i.durationSecs - 1 / i.fps) throw new Error('pickup: the blend runs past the end of the cut; move the beat or use fewer blend frames');
  return {
    inSecs: r3(i.inSecs),
    outSecs: r3(i.outSecs),
    fps: i.fps,
    durationSecs: i.durationSecs,
    blendFrames,
    blendSecs: r3(blendSecs),
    startSecs: r3(startSecs),
    endSecs: r3(endSecs),
    neededSecs: r3(gap + 2 * blendSecs),
  };
}

export interface PickupRoute {
  id: 'free-wan' | 'runway-gen45' | 'runway-keyframes' | 'code';
  cost: string;
  /** Whether the route can also pin the last frame (a true bridge) or only the first. */
  pinsLastFrame: boolean;
  /** Seconds to generate (models take whole seconds; a little spare lets the splice pick its start). */
  generateSecs: number;
  note: string;
}

/**
 * The ways to make a pickup, cheapest first (production principle: cheapest means that still holds
 * the look). Paid routes need the owner's yes, with the exact prompt shown first.
 */
export function pickupRoutes(w: PickupWindow): PickupRoute[] {
  const secs = Math.max(2, Math.ceil(w.neededSecs + 0.5));
  return [
    {
      id: 'code',
      cost: 'free',
      pinsLastFrame: true,
      generateSecs: secs,
      note: 'When the shot is code-made (cpp-3d-styles, code-3d-inserts, Remotion, the anime engine): re-render just the window with the fix. Always the first choice for code shots.',
    },
    {
      id: 'free-wan',
      cost: 'free (ZeroGPU quota, about 1 to 2 takes a day)',
      pinsLastFrame: false,
      generateSecs: Math.min(5, secs),
      note:
        secs > 5
          ? 'Wan 2.2 I2V on the free lane gives 5 s at most: shrink the window or blend two takes. First frame only, so the end join leans on the blend. Upscale to the cut size (the splice does it) and check the join.'
          : 'Wan 2.2 I2V on the free lane (free-gen/request.json, engine video-wan) from first.png. First frame only, so the end join leans on the blend.',
    },
    {
      id: 'runway-gen45',
      cost: `${secs * RUNWAY_GEN45_CREDITS_PER_SEC} credits (${secs} s at ${RUNWAY_GEN45_CREDITS_PER_SEC}/s)`,
      pinsLastFrame: false,
      generateSecs: secs,
      note: 'House-standard look and faces. First frame only. Owner yes and prompt review before spending.',
    },
    {
      id: 'runway-keyframes',
      cost: 'check the model price on Runway before asking',
      pinsLastFrame: true,
      generateSecs: secs,
      note: 'A true bridge: promptImage [{first.png, position "first"}, {last.png, position "last"}]. Only models that accept a "last" position (check the current Runway API docs for the model before use). Owner yes first.',
    },
  ];
}

export interface SpliceOptions {
  /** Output size; the pickup is scaled and centre-cropped to fill it. */
  width: number;
  height: number;
  /** Seconds into the pickup where the used stretch starts (skip a settling first beat). */
  pickupOffsetSecs?: number;
  /** Retiming of the pickup: 1 = as made, 1.1 = 10% faster. Must stay in PICKUP_SPEED_RANGE. */
  speed?: number;
}

/**
 * The ffmpeg filter graph for the splice. Inputs: 0 = the cut (head), 1 = the pickup, 2 = the cut
 * again (tail). The cut is opened twice rather than split, because a split with diverging trims
 * stalls ffmpeg (see lib/loop-seam.ts). Output label: [v]. Audio is not touched here: the caller
 * maps 0:a and copies it.
 */
export function pickupSpliceFilter(w: PickupWindow, o: SpliceOptions): string {
  const speed = o.speed ?? 1;
  const [lo, hi] = PICKUP_SPEED_RANGE;
  if (!(speed >= lo && speed <= hi)) throw new Error(`pickup: speed ${speed} is outside ${lo} to ${hi}; regenerate instead of stretching`);
  const off = o.pickupOffsetSecs ?? 0;
  if (off < 0) throw new Error('pickup: offset cannot be negative');
  const norm = `fps=${w.fps},scale=${o.width}:${o.height}:force_original_aspect_ratio=increase,crop=${o.width}:${o.height},setsar=1,format=yuv420p,settb=AVTB`;
  const pts = speed === 1 ? 'PTS-STARTPTS' : `(PTS-STARTPTS)/${speed}`;
  const head = `[0:v]trim=end=${w.inSecs},setpts=PTS-STARTPTS,${norm}[h]`;
  const pick = `[1:v]trim=start=${r3(off)},setpts=${pts},${norm},trim=duration=${w.neededSecs},setpts=PTS-STARTPTS[p]`;
  if (w.blendFrames === 0) {
    const tail = `[2:v]trim=start=${w.outSecs},setpts=PTS-STARTPTS,${norm}[t]`;
    return `${head};${pick};${tail};[h][p][t]concat=n=3:v=1:a=0[v]`;
  }
  const tail = `[2:v]trim=start=${w.outSecs},setpts=PTS-STARTPTS,${norm}[t]`;
  return (
    `${head};${pick};${tail};` +
    `[h][p]xfade=transition=fade:duration=${w.blendSecs}:offset=${w.startSecs}[hp];` +
    `[hp][t]xfade=transition=fade:duration=${w.blendSecs}:offset=${w.outSecs}[v]`
  );
}

/** ffmpeg arguments for the whole splice. The cut's audio is copied bit for bit. */
export function pickupSpliceArgs(cut: string, pickup: string, out: string, w: PickupWindow, o: SpliceOptions & { preset?: string }): string[] {
  return [
    '-v', 'error', '-y',
    '-i', cut,
    '-i', pickup,
    '-i', cut,
    '-filter_complex', pickupSpliceFilter(w, o),
    '-map', '[v]', '-map', '0:a?',
    '-c:v', 'libx264', '-preset', o.preset ?? 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p',
    '-r', String(w.fps),
    '-c:a', 'copy',
    '-movflags', '+faststart',
    out,
  ];
}

/** Needed pickup length against what was made; problems mean the splice cannot run. */
export function pickupLengthProblems(w: PickupWindow, pickupSecs: number, o: { pickupOffsetSecs?: number; speed?: number } = {}): string[] {
  const usable = (pickupSecs - (o.pickupOffsetSecs ?? 0)) / (o.speed ?? 1);
  if (usable + 1e-3 >= w.neededSecs) return [];
  const fit = r3((pickupSecs - (o.pickupOffsetSecs ?? 0)) / w.neededSecs);
  return [
    `pickup: ${usable.toFixed(2)} s usable, the window needs ${w.neededSecs} s. Regenerate longer, lower the offset, or retime with speed ${fit} if that is within ${PICKUP_SPEED_RANGE.join(' to ')}`,
  ];
}

export interface PickupCheckMetrics {
  cutSecs: number;
  outSecs: number;
  fps: number;
  /** Audio packets in the cut and in the result (a copied stream has the same count). */
  cutAudioPackets: number;
  outAudioPackets: number;
  /** SSIM of the cut's frame at in-B against the pickup's first used frame. */
  startJoinSsim: number;
  /** SSIM of the cut's frame at out+B against the pickup's last used frame. */
  endJoinSsim: number;
}

/** Problems with a finished splice; empty means it passes. */
export function pickupCheckProblems(m: PickupCheckMetrics): string[] {
  const out: string[] = [];
  if (Math.abs(m.outSecs - m.cutSecs) > 1.5 / m.fps) {
    out.push(`length: the result is ${m.outSecs.toFixed(3)} s, the cut was ${m.cutSecs.toFixed(3)} s; audio and captions would drift`);
  }
  if (m.cutAudioPackets !== m.outAudioPackets) {
    out.push(`audio: ${m.outAudioPackets} packets against ${m.cutAudioPackets} in the cut; the soundtrack must be copied untouched`);
  }
  if (m.startJoinSsim < PICKUP_MIN_JOIN_SSIM) {
    out.push(`start join: the pickup opens at SSIM ${m.startJoinSsim.toFixed(2)} against the cut (needs ${PICKUP_MIN_JOIN_SSIM}); regenerate from first.png or move the offset`);
  }
  if (m.endJoinSsim < PICKUP_MIN_JOIN_SSIM) {
    out.push(`end join: the pickup closes at SSIM ${m.endJoinSsim.toFixed(2)} against the cut (needs ${PICKUP_MIN_JOIN_SSIM}); use a route that pins last.png, add blend frames, or put the end on a cut`);
  }
  return out;
}

// ---- ffmpeg helpers (used by scripts/pickup.ts and the tests) ----

export interface VideoInfo {
  width: number;
  height: number;
  fps: number;
  durationSecs: number;
  hasAudio: boolean;
}

export function probeVideo(path: string): VideoInfo {
  const raw = execFileSync(
    'ffprobe',
    ['-v', 'error', '-show_entries', 'stream=codec_type,width,height,avg_frame_rate:format=duration', '-of', 'json', path],
    { encoding: 'utf8' },
  );
  const j = JSON.parse(raw) as { streams: { codec_type: string; width?: number; height?: number; avg_frame_rate?: string }[]; format: { duration: string } };
  const v = j.streams.find((s) => s.codec_type === 'video');
  if (!v || !v.width || !v.height) throw new Error(`pickup: no video stream in ${path}`);
  const [n, d] = (v.avg_frame_rate ?? '30/1').split('/').map(Number);
  return { width: v.width, height: v.height, fps: r3(n / (d || 1)), durationSecs: Number(j.format.duration), hasAudio: j.streams.some((s) => s.codec_type === 'audio') };
}

export function audioPackets(path: string): number {
  const r = spawnSync('ffprobe', ['-v', 'error', '-select_streams', 'a:0', '-count_packets', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', path], { encoding: 'utf8' });
  const n = Number(r.stdout.trim());
  return Number.isFinite(n) ? n : 0;
}

/** Save the frame at `secs` as a PNG. */
export function grabFrame(video: string, secs: number, png: string): void {
  execFileSync('ffmpeg', ['-v', 'error', '-y', '-ss', String(r3(Math.max(0, secs))), '-i', video, '-frames:v', '1', png]);
}

/** SSIM of two stills (scaled to the first one's size). */
export function stillSsim(a: string, b: string): number {
  const dir = mkdtempSync(join(tmpdir(), 'pickup-ssim-'));
  const log = join(dir, 'ssim.log');
  execFileSync('ffmpeg', ['-v', 'error', '-i', a, '-i', b, '-lavfi', `[1][0]scale2ref[b][a];[a][b]ssim=stats_file=${log}`, '-f', 'null', '-']);
  const m = readFileSync(log, 'utf8').match(/All:([0-9.]+)/);
  return m ? Number(m[1]) : 0;
}
