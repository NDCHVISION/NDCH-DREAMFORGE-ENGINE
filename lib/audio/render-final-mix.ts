/**
 * Music Intelligence — Final Mix Renderer
 *
 * Produces three preview artifacts:
 *   1. music-only preview (extracted window, normalized)
 *   2. voice + music preview (mixed audio file)
 *   3. final mixed video (video + mixed audio, matching source video)
 *
 * Uses the MixPlan produced by build-mix-plan.ts. Does not modify any
 * existing reel artifact. Output goes to a dedicated output directory.
 *
 * NON-DESTRUCTIVE LAW: source video and voice files are never overwritten.
 */

import { musicIntroFilter } from '../opening-audio.ts';
import { LOOP_CROSSFADE_SECS, seamlessBedFilter } from '../loop-seam.ts';
import { execSync, execFileSync, spawnSync } from 'node:child_process';
import { existsSync, mkdirSync, renameSync } from 'node:fs';
import { join } from 'node:path';
import type { MixPlan } from './types.ts';

/**
 * Music part of the final mix, ending in [music]. `musicIdx` is the music input
 * (the extraction window). With loop_audio "seamless", a bed from the first
 * frame and room in the track past the window, the bed crosses the loop point
 * (lib/loop-seam.ts) and needs the music again as input `tailIdx`, extracted from
 * the window end (`tailInput`). Otherwise the older fade-out.
 */
export function musicChain(
  mixPlan: MixPlan,
  musicIdx: number,
  tailIdx: number,
  sourceDurationSecs: number,
  musicSourcePath = '',
): { tailInput: string; filter: string } {
  const start = mixPlan.music_extraction_start_seconds;
  const end = mixPlan.music_extraction_end_seconds;
  const d = end - start;
  const startSecs = mixPlan.music_start_seconds ?? 0;
  const overrun = Math.min(LOOP_CROSSFADE_SECS, Math.max(0, sourceDurationSecs - end));
  if (mixPlan.loop_audio === 'seamless' && startSecs === 0 && overrun >= 0.3) {
    return {
      tailInput: `-ss ${end.toFixed(3)} -to ${(end + overrun).toFixed(3)} -i "${musicSourcePath}" `,
      filter:
        seamlessBedFilter(musicIdx, tailIdx, 'bed', d, mixPlan.music_initial_gain_db, overrun) + ';' +
        `[bed]aloop=loop=-1:size=2e+09${tailLiftFilter(mixPlan)}[music];`,
    };
  }
  const fadeOutStart = Math.max(0, d - mixPlan.music_fade_out_seconds);
  return {
    tailInput: '',
    filter:
      `[${musicIdx}:a]volume=${mixPlan.music_initial_gain_db}dB,` +
      musicIntroFilter({ musicFadeInSecs: mixPlan.music_fade_in_seconds, musicStartSecs: startSecs }) +
      `afade=t=out:st=${fadeOutStart.toFixed(3)}:d=${mixPlan.music_fade_out_seconds},` +
      `aloop=loop=-1:size=2e+09[music];`,
  };
}

/**
 * Lift the bed after the last word (mix plan `music_tail_lift`), ramped, so the
 * music carries into the loop point instead of sitting at its under-voice level.
 */
export function tailLiftFilter(mixPlan: MixPlan): string {
  const l = mixPlan.music_tail_lift;
  if (!l || l.gain_db <= 0) return '';
  const r = `min(1,max(0,(t-${l.start_seconds})/${l.ramp_seconds}))`;
  return `,volume='pow(10,${l.gain_db}*${r}/20)':eval=frame`;
}

function sourceDuration(path: string): number {
  try {
    return Number(execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path], { encoding: 'utf8' }).trim()) || 0;
  } catch {
    return 0;
  }
}

function ffRun(cmd: string): void {
  execSync(cmd, { maxBuffer: 5 * 1024 * 1024, stdio: 'pipe' });
}

function ensureDir(dir: string): void {
  if (!existsSync(dir)) mkdirSync(dir, { recursive: true });
}

export interface RenderPaths {
  musicOnly: string;
  voiceMusic: string | null;
  finalVideo: string | null;
}

/**
 * Render the selected music window as a standalone normalized MP3.
 * Always available — requires only the source music file.
 */
export function renderMusicOnlyPreview(
  musicSourcePath: string,
  mixPlan: MixPlan,
  outputDir: string,
): string {
  ensureDir(outputDir);
  const outPath = join(outputDir, `${mixPlan.reel_id}_music_only.mp3`);
  const start = mixPlan.music_extraction_start_seconds.toFixed(3);
  const end = mixPlan.music_extraction_end_seconds.toFixed(3);

  ffRun(
    `ffmpeg -y -ss ${start} -to ${end} -i "${musicSourcePath}" ` +
    `-af "loudnorm=I=${mixPlan.loudness_target_lufs}:TP=${mixPlan.true_peak_target_dbfs}:LRA=11" ` +
    `-ar 44100 -b:a 192k "${outPath}"`,
  );
  return outPath;
}

/**
 * Render voice + music preview audio.
 * Requires a voice file (pre-rendered narration).
 * Returns null if voice file does not exist.
 */
export function renderVoiceMusicPreview(
  musicSourcePath: string,
  voicePath: string,
  mixPlan: MixPlan,
  outputDir: string,
): string | null {
  if (!existsSync(voicePath)) {
    console.warn(`    [WARN] Voice file not found: ${voicePath} — skipping voice+music preview`);
    return null;
  }

  ensureDir(outputDir);
  const outPath = join(outputDir, `${mixPlan.reel_id}_voice_music.mp3`);
  const start = mixPlan.music_extraction_start_seconds.toFixed(3);
  const end = mixPlan.music_extraction_end_seconds.toFixed(3);
  const music = musicChain(mixPlan, 0, 2, sourceDuration(musicSourcePath), musicSourcePath);

  // Input 0: music (extracted window)
  // Input 1: voice
  // Input 2: the music past the window end (seamless loop only)
  ffRun(
    `ffmpeg -y -ss ${start} -to ${end} -i "${musicSourcePath}" -i "${voicePath}" ` +
    music.tailInput +
    `-filter_complex ` +
    `"` + music.filter +
    `[1:a]asplit=2[voice][duckref];` +
    `[music][duckref]sidechaincompress=${mixPlan.ducking_filter}[ducked];` +
    `[ducked][voice]amix=inputs=2:duration=shortest[out]" ` +
    `-map "[out]" -ar 44100 -b:a 192k "${outPath}"`,
  );
  return outPath;
}

/**
 * Render final mixed video: source video + voice+music audio track.
 * Returns null if source video or voice file does not exist.
 * Never overwrites the source video — writes to outputDir.
 */
export function renderFinalMixedVideo(
  musicSourcePath: string,
  voicePath: string,
  videoPath: string,
  mixPlan: MixPlan,
  outputDir: string,
): string | null {
  if (!existsSync(videoPath)) {
    console.warn(`    [WARN] Video file not found: ${videoPath} — skipping final mixed video`);
    return null;
  }
  if (!existsSync(voicePath)) {
    console.warn(`    [WARN] Voice file not found: ${voicePath} — skipping final mixed video`);
    return null;
  }

  ensureDir(outputDir);
  const outPath = join(outputDir, `${mixPlan.reel_id}_final_mixed.mp4`);
  const start = mixPlan.music_extraction_start_seconds.toFixed(3);
  const end = mixPlan.music_extraction_end_seconds.toFixed(3);
  const music = musicChain(mixPlan, 1, 3, sourceDuration(musicSourcePath), musicSourcePath);

  // Input 0: video (video stream taken from this)
  // Input 1: music extracted window
  // Input 2: voice
  // Input 3: the music past the window end (seamless loop only)
  ffRun(
    `ffmpeg -y -i "${videoPath}" ` +
    `-ss ${start} -to ${end} -i "${musicSourcePath}" ` +
    `-i "${voicePath}" ` +
    music.tailInput +
    `-filter_complex ` +
    `"` + music.filter +
    `[2:a]asplit=2[voice][duckref];` +
    `[music][duckref]sidechaincompress=${mixPlan.ducking_filter}[ducked];` +
    `[ducked][voice]amix=inputs=2:duration=shortest[mixed];` +
    `[mixed]loudnorm=I=${mixPlan.loudness_target_lufs}:TP=${mixPlan.true_peak_target_dbfs}:LRA=11,` +
    `apad[audio]" ` +
    `-map 0:v:0 -map "[audio]" ` +
    `-c:v copy -c:a aac -b:a 256k ` +
    `-shortest "${outPath}"`,
  );
  // The one-pass loudnorm above runs in dynamic mode over a short, ducked mix and lands
  // about 2 LU under target (033 BEARING: -16.2 for -14), so master the finished mix.
  masterLoudnessInPlace(outPath, mixPlan.loudness_target_lufs);
  return outPath;
}

/** Integrated loudness (LUFS) and true peak (dBTP) of a file's audio, as encoded. */
export function measureLoudness(path: string): { lufs: number; truePeakDb: number } {
  const r = spawnSync('ffmpeg', ['-hide_banner', '-nostats', '-i', path, '-af', 'ebur128=peak=true', '-f', 'null', '-'], { encoding: 'utf8' });
  const i = [...r.stderr.matchAll(/I:\s+(-?[\d.]+) LUFS/g)].pop();
  const tp = [...r.stderr.matchAll(/True peak:\s+Peak:\s+(-?[\d.]+|-inf) dBFS/g)].pop();
  if (!i || !tp) throw new Error(`loudness measurement failed: ${r.stderr.slice(-300)}`);
  return { lufs: Number(i[1]), truePeakDb: tp[1] === '-inf' ? -Infinity : Number(tp[1]) };
}

/** The finished file's true peak must be at or under this (house standard, -1 dBTP). */
export const MASTER_TRUE_PEAK_MAX_DB = -1;
/**
 * AAC bitrate for the mastering passes. At 192k the encoder's true-peak overshoot on hard
 * transients is erratic (038 FREE FALL: +0.2, -2.5, +0.7 dBTP across passes; a lower limit
 * once gave a higher peak), so the limiter kept ratcheting down and loudness never settled
 * (-14.7 LUFS after 6 passes). At 256k the peak tracks the limiter within about 0.2 dB,
 * matching the end card and master-final.sh, which already encode at 256k.
 */
export const MASTER_AAC_BITRATE = '256k';
/** Where the limiter starts. AAC at 192k added up to about 0.6 dB of overshoot (031 SAME IRON: -1.2 dBFS limit, -0.6 dBTP out). */
export const MASTER_LIMIT_START_DB = -1.8;

/**
 * Next limiter ceiling after a pass: lowered by however far the encoded true peak went over
 * the maximum, plus a 0.2 dB margin; unchanged when the peak held.
 */
export function nextLimitDb(limitDb: number, truePeakDb: number): number {
  if (truePeakDb <= MASTER_TRUE_PEAK_MAX_DB) return limitDb;
  return Math.round((limitDb - (truePeakDb - MASTER_TRUE_PEAK_MAX_DB) - 0.2) * 100) / 100;
}

/**
 * Next gain after a pass. The compressor and limiter give diminishing returns as the mix gets
 * louder (039 HEARTWOOD: +3.8, +0.7, +0.3 dB of gain moved loudness 3.1, 0.4, 0.2 LU), so a
 * one-to-one correction crawls and ran out of passes at -14.4 LUFS in CI. Once two passes exist,
 * step by the measured slope (secant), clamped to 0.3..1 LU per dB; the first step assumes 1:1.
 */
export function nextGainDb(
  gain: number,
  lufs: number,
  targetLufs: number,
  prev?: { gain: number; lufs: number },
): number {
  let slope = 1;
  if (prev && Math.abs(gain - prev.gain) > 0.05) {
    slope = (lufs - prev.lufs) / (gain - prev.gain);
    slope = Math.min(1, Math.max(0.3, slope));
  }
  return Math.round((gain + (targetLufs - lufs) / slope) * 100) / 100;
}

/**
 * Masters a video's audio to targetLufs with a true peak at or under -1 dBTP (video copied).
 * The house chain from the hand-scored reels (FRAMES, PARALLAX): a gentle compressor
 * (-22 dB, 3:1), gain, then an oversampled limiter. Each pass measures the ENCODED file:
 * the gain is corrected until loudness is within 0.3 LU, and the limiter is lowered until
 * the AAC encode's true peak is at or under -1 dBTP. Throws if it can't get both.
 */
export function masterLoudnessInPlace(videoPath: string, targetLufs: number): void {
  const before = measureLoudness(videoPath).lufs;
  const tmp = videoPath.replace(/\.mp4$/, '.master.mp4');
  // The compressor takes about 6 dB off this kind of mix; start there and correct.
  let gain = targetLufs - before + 6;
  let limitDb = MASTER_LIMIT_START_DB;
  let after = { lufs: before, truePeakDb: 0 };
  let ok = false;
  let prev: { gain: number; lufs: number } | undefined;
  for (let pass = 0; pass < 8; pass++) {
    execFileSync('ffmpeg', [
      '-v', 'error', '-y', '-i', videoPath, '-c:v', 'copy',
      '-af', `acompressor=threshold=-22dB:ratio=3:attack=5:release=90:makeup=1,volume=${gain.toFixed(2)}dB,aresample=192000,alimiter=limit=${Math.pow(10, limitDb / 20).toFixed(4)}:attack=1:release=60:level=false,aresample=48000`,
      '-ar', '48000', '-c:a', 'aac', '-b:a', MASTER_AAC_BITRATE, tmp,
    ]);
    after = measureLoudness(tmp);
    const levelOk = Math.abs(after.lufs - targetLufs) <= 0.3;
    const peakOk = after.truePeakDb <= MASTER_TRUE_PEAK_MAX_DB;
    if (levelOk && peakOk) { ok = true; break; }
    if (!levelOk) {
      const next = nextGainDb(gain, after.lufs, targetLufs, prev);
      prev = { gain, lufs: after.lufs };
      gain = next;
    }
    limitDb = nextLimitDb(limitDb, after.truePeakDb);
  }
  if (!ok) {
    throw new Error(
      `mastering failed: ${after.lufs.toFixed(1)} LUFS (target ${targetLufs} ±0.3), true peak ${after.truePeakDb.toFixed(1)} dBTP (max ${MASTER_TRUE_PEAK_MAX_DB})`,
    );
  }
  renameSync(tmp, videoPath);
  console.log(`    loudness: ${before.toFixed(1)} → ${after.lufs.toFixed(1)} LUFS, true peak ${after.truePeakDb.toFixed(1)} dBTP (limiter ${limitDb} dBFS)`);
}

export function renderAll(
  musicSourcePath: string,
  voicePath: string | null,
  videoPath: string | null,
  mixPlan: MixPlan,
  outputDir: string,
): RenderPaths {
  console.log('  [render] music-only preview…');
  const musicOnly = renderMusicOnlyPreview(musicSourcePath, mixPlan, outputDir);
  console.log(`    → ${musicOnly}`);

  let voiceMusic: string | null = null;
  if (voicePath) {
    console.log('  [render] voice + music preview…');
    voiceMusic = renderVoiceMusicPreview(musicSourcePath, voicePath, mixPlan, outputDir);
    if (voiceMusic) console.log(`    → ${voiceMusic}`);
  }

  let finalVideo: string | null = null;
  if (videoPath && voicePath) {
    console.log('  [render] final mixed video…');
    finalVideo = renderFinalMixedVideo(musicSourcePath, voicePath, videoPath, mixPlan, outputDir);
    if (finalVideo) console.log(`    → ${finalVideo}`);
  }

  return { musicOnly, voiceMusic, finalVideo };
}
