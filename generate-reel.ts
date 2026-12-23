/**
 * NDCH Vision — Reel Generator
 * ElevenLabs TTS  →  Runway Gen-4  →  FFmpeg merge  →  GitHub Release
 *
 * Required env vars
 * ─────────────────
 *   ELEVENLABS_API_KEY   Your ElevenLabs API key
 *   RUNWAY_API_KEY       Your Runway ML API key
 *   GITHUB_TOKEN         Auto-injected in Actions (needs contents:write)
 *   REEL_SCRIPT          Voiceover text fallback when REEL_SPEC_PATH is absent
 *   REEL_PROMPT          Visual prompt fallback when JSON inputs do not resolve one
 *
 * Optional JSON inputs
 * ────────────────────
 *   ENGINE_CONFIG_PATH  Global engine config JSON with styles/defaults
 *   REEL_SPEC_PATH      Per-reel production brief/spec JSON
 *
 * Optional audio enhancement
 * ──────────────────────────
 *   REEL_MUSIC_PATH     Absolute path to an ambient music file (mp3/wav/aac).
 *                       If absent, the engine also checks assets/ambient-drone.mp3
 *                       relative to the repo root. If neither is found AND the reel
 *                       spec contains a music_config.description field, the engine
 *                       calls the ElevenLabs Sound Generation API to produce a
 *                       22-second ambient loop from that description automatically.
 *                       Music is mixed at −18 dB with a short fade-in (opening_audio; default 0.2 s) and 2.0 s
 *                       fade-out, plus adaptive ducking under narration for clearer
 *                       voice-forward playback.
 *
 * Subtitles
 * ─────────
 *   TTS is requested via the ElevenLabs with-timestamps endpoint, so subtitle
 *   cues are built from real word-level timings (with graceful fallback to
 *   estimated timing). When the reel spec carries a subtitle_config, a styled
 *   .ass file is generated (font/colors/highlight words from the spec) and
 *   burned into the final video — Instagram ignores sidecar files, so burned
 *   captions are what muted viewers actually see. An .srt sidecar is still
 *   uploaded next to the video. Set "burn_in": false in subtitle_config to
 *   keep sidecar-only behavior.
 *
 * Writes REEL_VIDEO_URL to $GITHUB_ENV so publish-reel.ts picks it up.
 *
 * Node ≥ 18 + ffmpeg on PATH required.
 */

import { writeFileSync, readFileSync, existsSync, appendFileSync, copyFileSync, renameSync, mkdirSync } from 'node:fs';
import { execSync, execFileSync, spawnSync }                                                 from 'node:child_process';
import { randomUUID }                                               from 'node:crypto';
import { tmpdir }                                                   from 'node:os';
import { join, resolve }                                            from 'node:path';
import { fileURLToPath }                                            from 'node:url';
import { type ResolvedProductionPlan } from './reel-plan.ts';
import { validateCompiledReel } from './reel-validation.ts';
import { requestBuffer, requestJson, requestText } from './http-client.ts';
import { ENGINE_DEFAULTS } from './engine-defaults.ts';
import { loadGenerateRuntimeConfig, type GenerateRuntimeConfig } from './config/env.ts';
import {
  type ReelScenePlan,
  type SceneAllocationEntry,
  buildSceneTimeline,
  limitWords,
  normalizeWhitespace,
  planNarrationScenes,
} from './lib/scene-planning.ts';
import {
  type SubtitleCue,
  buildFallbackSubtitleCues,
} from './lib/subtitles.ts';
import {
  type ElevenLabsAlignment,
  type WordTiming,
  buildWordTimingsFromAlignment,
  buildCuesFromWordTimings,
} from './lib/elevenlabs-alignment.ts';
import {
  buildAssDocument,
  parseSubtitleStyle,
} from './lib/ass-subtitles.ts';
import {
  buildAdaptiveMusicMixFilter,
  resolveMusicTrackPath,
  seamlessMusicInputs,
  usesSeamlessBed,
} from './lib/audio-mixing.ts';
import {
  buildOpeningEventMixFilter,
  describeOpeningAudio,
  type ResolvedOpeningAudio,
  type ResolvedSoundEvent,
} from './lib/opening-audio.ts';
import { checkOpeningAudio } from './lib/opening-audio-check.ts';
import { planSegmentAnchors, buildAnchorFilter, conformClipFilter, leadsForTransitions } from './lib/segment-anchor.ts';
import { resolveClipSource, CLIP_SOURCE_MAX_SLOW } from './lib/clip-source.ts';
import { loopLightFilter } from './lib/loop-light.ts';
import { resolveClipGrade, clipGradeFilter } from './lib/clip-grade.ts';
import { applyVoiceHolds, type VoiceHold } from './lib/voice-holds.ts';
import { resolveTransitions, resolveTransitionKinds, clipLengthsWithTransitions, buildTransitionGraph } from './lib/transitions.ts';
import { outputScaleFilter, parseLoudnormJson, loudnormApplyFilter, AMBIENCE_TRIM_FILTER, ambienceLoopFilter, SAFE_ZONE_MAX_WORDS_PER_CUE } from './lib/finish.ts';
import { clearOfLastWord, endTitleAss, keepOnScreen } from './lib/end-title.ts';
import { measureCueBands, withScrims } from './lib/caption-law.ts';
import { reelEndSecs, trimLastWindow } from './lib/end-tail.ts';
import type { TimedSoundEvent } from './lib/sound-events.ts';
import {
  getRunwayPollDelayMs,
  getRunwayRetryDelayMs,   checkRunwayCreditBalance,   assertSufficientRunwayCredits,   estimateRunwayCostCredits,
} from './lib/runway-resilience.ts';
import { parseOnlyClips, clipsToGenerate } from './lib/clip-selection.ts';
import { preflightBudget } from './lib/production-rules.ts';
import { tailTrimPoint, TAIL_FADE_SECONDS } from './lib/voice-tail.ts';
import { parseI2vPlan, clipCostCredits, imageDataUri, type I2vClip } from './lib/i2v-plan.ts';

/** Clips that start from an approved still (image-to-video), by 0-based index. Set from I2V_PLAN. */
let i2vClips = new Map<number, I2vClip>();

/** End rule (lib/end-tail.ts): where the reel ends, set once the narration is placed. */
let reelEnd: { endSecs: number; fullSecs: number } | undefined;

const DR_NKRUMAH_VOICE_ID        = 'C9Uh5MFptuXa176UlaXE'; // Dr. Nkrumah's voice — always takes precedence over any spec or engine default
const DEFAULT_VOICE_ID           = ENGINE_DEFAULTS.defaultVoiceId;
const DEFAULT_ELEVENLABS_MODEL   = ENGINE_DEFAULTS.defaultModelId;
const DEFAULT_OUTPUT_FORMAT      = 'mp3_44100_192';
const TMP                        = tmpdir();
const MAX_REEL_SECS              = ENGINE_DEFAULTS.maxDurationSeconds;
const RUNWAY_TIMEOUT_MS          = 1_500_000; // 25 min — THROTTLED tasks can queue for a long time
const RUNWAY_MAX_TASK_ATTEMPTS   = 4;
const CLIP_CHECKPOINT_PATH       = process.env.CLIP_CHECKPOINT_PATH ?? join(TMP, 'runway-clip-checkpoint.json');
const MUSIC_ASSET_RELATIVE_PATH  = 'assets/ambient-drone.mp3';
const AMBIENCE_CACHE_PATH        = join(TMP, 'background-ambience.mp3');
const OPENING_EVENT_PATH         = join(TMP, 'opening-sound-event.mp3');
const OPENING_CHECK_PATH         = join(TMP, 'opening-audio-check.json');
const ELEVENLABS_SFX_MAX_SECS    = 22;     // hard cap from ElevenLabs sound-generation API
const ELEVENLABS_SFX_TIMEOUT_MS  = 60_000;
const DEFAULT_HTTP_TIMEOUT_MS    = 45_000;
const ELEVENLABS_TIMESTAMP_TIMEOUT_MS = 120_000; // JSON response carries base64 audio — allow extra time
const MANAGED_RELEASE_TAG        = 'reel-latest';
const MANAGED_RELEASE_NAME       = 'NDCH Dreamforge Latest Reel';

const sleep = (ms: number) => new Promise<void>(r => setTimeout(r, ms));

// ── Clip checkpoint -- persists completed clip paths across attempts/runs ──
function loadClipCheckpoint(): Record<number, string> {
  try {
    if (existsSync(CLIP_CHECKPOINT_PATH)) {
      const raw = JSON.parse(readFileSync(CLIP_CHECKPOINT_PATH, 'utf-8')) as Record<string, string>;
      return Object.fromEntries(Object.entries(raw).map(([k, v]) => [Number(k), v]));
    }
  } catch (err) {
    // Starting over regenerates every clip and spends Runway credits again, so say so.
    console.warn(`[checkpoint] ${CLIP_CHECKPOINT_PATH} is unreadable (${(err as Error).message}); all clips will be regenerated.`);
  }
  return {};
}

function saveClipCheckpoint(clipIndex: number, videoPath: string): void {
  const checkpoint = loadClipCheckpoint();
  checkpoint[clipIndex] = videoPath;
  writeFileSync(CLIP_CHECKPOINT_PATH, JSON.stringify(checkpoint, null, 2));
  console.log(`         checkpoint: clip[${clipIndex + 1}] saved`);
}

let runtimeConfig: GenerateRuntimeConfig | undefined;

function getConfig(): GenerateRuntimeConfig {
  runtimeConfig ??= loadGenerateRuntimeConfig(process.env, {
      defaultVoiceId: DEFAULT_VOICE_ID,
      defaultModelId: DEFAULT_ELEVENLABS_MODEL,
      releaseTag: MANAGED_RELEASE_TAG,
      releaseName: MANAGED_RELEASE_NAME,
      runwayConcurrency: 1, // serialise clips — reduces Runway throttle contention
    });
  return runtimeConfig;
}

function getMediaDuration(path: string): number {
  try {
    const duration = parseFloat(
      execSync(`ffprobe -v error -show_entries format=duration -of csv=p=0 "${path}"`)
        .toString()
        .trim()
    );
    if (!Number.isFinite(duration) || duration <= 0) {
      throw new Error(`invalid ffprobe duration: ${duration}`);
    }
    return duration;
  } catch (err) {
    throw new Error(`Failed to read media duration for ${path}: ${(err as Error).message}`);
  }
}

// ── Audio post-processing ─────────────────────────────────────────────────

/**
 * Applies cinematic audio post-processing to the raw voiceover:
 *   • 80 Hz low-shelf warm boost (+3 dB)    — adds body and gravitas
 *   • 3 kHz presence boost (+2 dB)           — cuts through ambient music
 *   • Loudness normalisation to −14 LUFS     — streaming-safe level (Instagram spec)
 *
 * Uses a single-pass loudnorm filter which is accurate to ±1 LU for speech.
 */
function processAudio(inputPath: string): string {
  console.log('         post-processing audio (EQ + LUFS normalisation)…');
  const outputPath = join(TMP, 'voiceover-processed.mp3');

  try {
    execSync(
      `ffmpeg -y -i "${inputPath}" ` +
      `-af "equalizer=f=80:width_type=o:width=2:g=3,` +
      `equalizer=f=3000:width_type=o:width=2:g=2,` +
      `loudnorm=I=-14:TP=-1.5:LRA=11" ` +
      `-ar 44100 -b:a 192k "${outputPath}"`,
      { stdio: 'inherit' }
    );
  } catch (err) {
    throw new Error(`Audio post-processing failed: ${(err as Error).message}`);
  }

  console.log(`         processed: ${outputPath}`);
  return outputPath;
}

/**
 * Generates a short ambient background loop via the ElevenLabs Sound Generation API.
 *
 * Uses music_config.description from the reel spec as the SFX prompt (first sentence
 * only — the API works best with concise descriptions). Generates ELEVENLABS_SFX_MAX_SECS
 * of audio; ffmpeg loops it to cover the full reel duration.
 *
 * Called automatically by mixMusicUnderVoice when no local track is found and the
 * reel spec contains a music_config.description. Every reel with a music_config will
 * get a contextually appropriate background without manual track management.
 */
async function generateElevenLabsAmbience(description: string): Promise<string> {
  const { elevenLabsKey } = getConfig();
  // Condense to first sentence — ElevenLabs SFX works best with short, clear prompts.
  // Split on sentence-ending punctuation or em-dash (common in NDCH specs).
  const sfxPrompt = description.split(/[.!?—]/).map(s => s.trim()).filter(Boolean)[0]
    ?? description.slice(0, 120);
  console.log(`         ElevenLabs SFX prompt: "${sfxPrompt.slice(0, 80)}…"`);
  console.log(`         requesting ${ELEVENLABS_SFX_MAX_SECS}s ambient loop…`);

  const audioBuffer = await requestBuffer(
    'https://api.elevenlabs.io/v1/sound-generation',
    {
      method: 'POST',
      headers: {
        'xi-api-key': elevenLabsKey,
        'Content-Type': 'application/json',
        'Accept': 'audio/mpeg',
      },
      body: JSON.stringify({
        text: sfxPrompt,
        duration_seconds: ELEVENLABS_SFX_MAX_SECS,
        prompt_influence: 0.3,
      }),
      timeoutMs: ELEVENLABS_SFX_TIMEOUT_MS,
      maxRetries: 2,
    }
  );

  // The generated clip fades in and out; looped as is, the bed drops to
  // silence at every seam. Trim the fades and join three copies with
  // crossfades so the bed is continuous for a whole reel.
  const rawAmbience = join(TMP, 'background-ambience-raw.mp3');
  writeFileSync(rawAmbience, audioBuffer);
  try {
    const trimmed = join(TMP, 'background-ambience-trimmed.wav');
    execFileSync('ffmpeg', ['-v', 'error', '-y', '-i', rawAmbience, '-af', AMBIENCE_TRIM_FILTER, trimmed]);
    execFileSync('ffmpeg', [
      '-v', 'error', '-y', '-i', trimmed, '-i', trimmed, '-i', trimmed,
      '-filter_complex', ambienceLoopFilter(), '-map', '[bed]',
      '-ar', '44100', '-b:a', '192k', AMBIENCE_CACHE_PATH,
    ]);
  } catch (err) {
    console.warn(`         [WARN] ambience seam smoothing failed (${(err as Error).message}); using the raw clip`);
    copyFileSync(rawAmbience, AMBIENCE_CACHE_PATH);
  }
  console.log(`         ambience saved: ${AMBIENCE_CACHE_PATH} (will loop to cover full reel)`);
  return AMBIENCE_CACHE_PATH;
}

/**
 * Optionally mixes a dark-ambient music track under the processed voiceover.
 *
 * Music source resolution order:
 *   1. REEL_MUSIC_PATH env var (absolute path)
 *   2. assets/ambient-drone.mp3 in the repo root
 *   3. ElevenLabs Sound Generation API (from music_config.description in reel spec)
 *   → Not found → skip gracefully, return voicePath unchanged
 *
 * Mix settings:
 *   • Volume: −18 dB (music sits well beneath the voice)
 *   • Fade-in: per reel from opening_audio (default 0.2 s; 0 allowed; optional delayed start)
 *   • Fade-out: 2.0 s (timed to end of narration)
 *   • Music loops indefinitely to cover any narration length
 *   • Sidechain ducking keeps narration dominant without hard pumping
 */
async function mixMusicUnderVoice(voicePath: string, audioDurationSecs: number): Promise<string> {
  const { musicPath: musicEnvPath, plan } = getConfig();
  const musicAssetPath = join(resolve('.'), MUSIC_ASSET_RELATIVE_PATH);
  let musicPath = resolveMusicTrackPath(musicEnvPath, musicAssetPath, existsSync(musicAssetPath));

  // Resolution path 3: ElevenLabs Sound Generation (auto, from spec music_config)
  if (!musicPath && plan.musicConfig?.description) {
    try {
      musicPath = await generateElevenLabsAmbience(plan.musicConfig.description);
    } catch (err) {
      console.warn(
        `         [WARN] ElevenLabs ambience generation failed (${(err as Error).message}) — skipping music layer`
      );
    }
  }

  if (!musicPath) {
    console.log(
      '         no music track found — skipping music layer ' +
      '(set REEL_MUSIC_PATH, add assets/ambient-drone.mp3, or add music_config.description to the reel spec)'
    );
    return voicePath;
  }

  console.log(`         mixing ambient music: ${musicPath}`);
  const mixedPath = join(TMP, 'voiceover-mixed.mp3');
  const filterGraph = buildAdaptiveMusicMixFilter(audioDurationSecs, plan.openingAudio, plan.loopAudio);

  try {
    execSync(
      `ffmpeg -y ` +
      `-stream_loop -1 -i "${musicPath}" ` +
      `-i "${voicePath}" ` +
      (usesSeamlessBed(plan.loopAudio, plan.openingAudio) ? seamlessMusicInputs(musicPath, audioDurationSecs) : '') +
      `-filter_complex "${filterGraph}" ` +
      `-map "[out]" -ar 44100 -b:a 192k "${mixedPath}"`,
      { stdio: 'inherit' }
    );
  } catch (err) {
    throw new Error(`Music mixing failed: ${(err as Error).message}`);
  }

  console.log(`         mixed: ${mixedPath}`);
  return mixedPath;
}

/** Generates the opening sound event with ElevenLabs sound generation. */
async function generateOpeningSoundEvent(event: ResolvedSoundEvent, outPath = OPENING_EVENT_PATH): Promise<string> {
  const { elevenLabsKey } = getConfig();
  console.log(`         opening sound event: "${(event.prompt ?? '').slice(0, 80)}" (${event.durationSecs}s)`);
  const audioBuffer = await requestBuffer('https://api.elevenlabs.io/v1/sound-generation', {
    method: 'POST',
    headers: {
      'xi-api-key': elevenLabsKey,
      'Content-Type': 'application/json',
      'Accept': 'audio/mpeg',
    },
    body: JSON.stringify({
      text: event.prompt,
      duration_seconds: event.durationSecs,
      prompt_influence: 0.6,
    }),
    timeoutMs: ELEVENLABS_SFX_TIMEOUT_MS,
    maxRetries: 2,
  });
  writeFileSync(outPath, audioBuffer);
  return outPath;
}

/**
 * Lays the opening sound event (if the reel has one) over the finished voice
 * and music track, then measures the result. Fails the run before any video
 * credits are spent if the event cannot be produced, the opening is silent,
 * or the mix clips.
 */
async function addOpeningSoundEvent(basePath: string, opening: ResolvedOpeningAudio): Promise<string> {
  console.log(`         opening audio: ${describeOpeningAudio(opening)}`);
  const event = opening.soundEvent;
  if (!event) return basePath;

  let eventPath: string;
  if (event.file) {
    eventPath = resolve('.', event.file);
    if (!existsSync(eventPath)) throw new Error(`opening_audio.sound_event.file not found: ${event.file}`);
  } else {
    try {
      eventPath = await generateOpeningSoundEvent(event);
    } catch (err) {
      throw new Error(`Opening sound event generation failed: ${(err as Error).message}`);
    }
  }

  const outPath = join(TMP, 'voiceover-opening.mp3');
  execFileSync('ffmpeg', [
    '-v', 'error', '-y',
    '-i', basePath,
    '-i', eventPath,
    '-filter_complex', buildOpeningEventMixFilter(event),
    '-map', '[out]', '-ar', '44100', '-b:a', '192k', outPath,
  ]);

  const check = checkOpeningAudio(outPath, opening);
  writeFileSync(OPENING_CHECK_PATH, JSON.stringify(check, null, 2));
  const opener = check.opening ? `opening mean ${check.opening.meanDb.toFixed(1)} dB, ` : '';
  console.log(`         opening check: ${opener}peak ${check.whole.maxDb.toFixed(2)} dBFS → ${check.ok ? 'ok' : 'FAILED'}`);
  if (!check.ok) throw new Error(`Opening audio check failed: ${check.issues.join('; ')}`);
  return outPath;
}

/**
 * Lays the reel's timed sound effects (sound_events) over the finished track,
 * one at a time, each through the same limiter as the opening event. Runs
 * before any video credits are spent, so a failed effect stops the run cheaply.
 */
async function addTimedSoundEvents(basePath: string, events: TimedSoundEvent[]): Promise<string> {
  let current = basePath;
  for (const [i, event] of events.entries()) {
    let eventPath: string;
    if (event.file) {
      eventPath = resolve('.', event.file);
      if (!existsSync(eventPath)) throw new Error(`sound_events[${i}].file not found: ${event.file}`);
    } else {
      try {
        eventPath = await generateOpeningSoundEvent(event, join(TMP, `sound-event-${i}.mp3`));
      } catch (err) {
        throw new Error(`sound_events[${i}] generation failed: ${(err as Error).message}`);
      }
    }
    const outPath = join(TMP, `voiceover-sfx-${i}.mp3`);
    execFileSync('ffmpeg', [
      '-v', 'error', '-y',
      '-i', current,
      '-i', eventPath,
      '-filter_complex', buildOpeningEventMixFilter(event),
      '-map', '[out]', '-ar', '44100', '-b:a', '192k', outPath,
    ]);
    console.log(`         sound event ${i + 1}: @${event.startSecs}s ${event.durationSecs}s ${event.gainDb} dB${event.note ? ` (${event.note})` : ''}`);
    current = outPath;
  }
  return current;
}

// ── Step 1: ElevenLabs voiceover ──────────────────────────────────────────

interface ElevenLabsTimestampResponse {
  audio_base64: string;
  alignment?: ElevenLabsAlignment;
  normalized_alignment?: ElevenLabsAlignment;
}

interface VoiceoverResult {
  audioPath: string;
  /** Word-level timings from the with-timestamps endpoint; empty when the
   *  endpoint failed and the binary fallback was used. */
  wordTimings: WordTiming[];
}

/**
 * A narration made outside ElevenLabs (seed `voice.file` + `voice.timings`, exported by the
 * workflow as VOICE_FILE / VOICE_TIMINGS): the free Chatterbox lane (free-gen `tts-chatterbox`,
 * scripts/assemble-free-voice.py). Word timings come from that script's alignment, so subtitles
 * and anchoring work as they do with ElevenLabs. Origin: 037 MAYBE, ElevenLabs quota spent (Dec 2026).
 */
function loadVoiceFile(audioPath: string, timingsPath: string): { audio: Buffer; words: WordTiming[] } {
  if (!existsSync(audioPath)) throw new Error(`VOICE_FILE not found: ${audioPath}`);
  if (!existsSync(timingsPath)) throw new Error(`VOICE_TIMINGS not found: ${timingsPath}`);
  const words = JSON.parse(readFileSync(timingsPath, 'utf8')) as WordTiming[];
  if (!Array.isArray(words) || !words.length || words.some((w) => typeof w.word !== 'string' || !(w.endSeconds >= w.startSeconds))) {
    throw new Error(`VOICE_TIMINGS ${timingsPath} must be a non-empty list of { word, startSeconds, endSeconds }`);
  }
  const mp3 = join(TMP, 'voiceover-file.mp3');
  execFileSync('ffmpeg', ['-v', 'error', '-y', '-i', audioPath, '-ac', '1', '-ar', '44100', '-b:a', '192k', mp3]);
  return { audio: readFileSync(mp3), words };
}

async function generateVoiceover(): Promise<VoiceoverResult> {
  if (process.env.VOICE_FILE) {
    console.log(`  [1/4] Voiceover from file (no ElevenLabs): ${process.env.VOICE_FILE}`);
    const { audio, words } = loadVoiceFile(process.env.VOICE_FILE, process.env.VOICE_TIMINGS ?? '');
    return finishVoiceover(audio, words);
  }
  console.log('  [1/4] Generating voiceover via ElevenLabs…');
  const { elevenLabsKey, plan } = getConfig();
  const voiceId      = DR_NKRUMAH_VOICE_ID; // immutable — overrides any spec or engine default
  const outputFormat = (plan.elevenLabs as Record<string, unknown>).outputFormat as string | undefined
                       ?? DEFAULT_OUTPUT_FORMAT;

  console.log(`         model : ${plan.elevenLabs.modelId}`);
  console.log(`         voice : ${voiceId}`);
  console.log(`         format: ${outputFormat}`);

  // ElevenLabs API:
  //   • voice_settings  → stability, similarity_boost, style, use_speaker_boost
  //   • speed           → top-level body field (NOT inside voice_settings)
  // The reel spec stores speed inside elevenLabs_config.voice_settings for
  // convenience; we extract it here to place it correctly in the request.
  const rawSettings  = (plan.elevenLabs.voiceSettings ?? {}) as Record<string, unknown>;
  const { speed, ...pureVoiceSettings } = rawSettings;

  if (speed !== undefined) {
    console.log(`         speed : ${speed}`);
  }

  const requestBody = JSON.stringify({
    text: plan.script,
    model_id: plan.elevenLabs.modelId,
    ...(Object.keys(pureVoiceSettings).length > 0 ? { voice_settings: pureVoiceSettings } : {}),
    ...(speed !== undefined ? { speed } : {}),
  });

  let audioBuffer: Buffer;
  let wordTimings: WordTiming[] = [];

  // Preferred path: with-timestamps endpoint — returns base64 audio plus
  // character-level alignment we collapse into exact word timings for
  // subtitle cues. Falls back to the plain binary endpoint on any failure
  // so a timestamps outage can never block a production run.
  try {
    console.log('         requesting TTS with word-level timestamps…');
    const tts = await requestJson<ElevenLabsTimestampResponse>(
      `https://api.elevenlabs.io/v1/text-to-speech/${voiceId}/with-timestamps?output_format=${outputFormat}`,
      {
        method: 'POST',
        headers: {
          'xi-api-key': elevenLabsKey,
          'Content-Type': 'application/json',
          'Accept': 'application/json',
        },
        body: requestBody,
        timeoutMs: ELEVENLABS_TIMESTAMP_TIMEOUT_MS,
        maxRetries: 3,
      }
    );

    if (!tts.audio_base64) {
      throw new Error('with-timestamps response missing audio_base64');
    }

    audioBuffer = Buffer.from(tts.audio_base64, 'base64');
    const alignment = tts.normalized_alignment ?? tts.alignment;
    wordTimings = alignment ? buildWordTimingsFromAlignment(alignment) : [];

    if (wordTimings.length > 0) {
      console.log(`         timestamps: ${wordTimings.length} word timings captured`);
    } else {
      console.warn('         [WARN] no usable alignment in response — subtitles will use estimated timing');
    }
  } catch (err) {
    const reason = err instanceof Error ? err.message : String(err);
    console.warn(`         [WARN] with-timestamps TTS failed (${reason}) — falling back to binary endpoint`);
    audioBuffer = await requestBuffer(
      `https://api.elevenlabs.io/v1/text-to-speech/${voiceId}?output_format=${outputFormat}`,
      {
        method: 'POST',
        headers: {
          'xi-api-key': elevenLabsKey,
          'Content-Type': 'application/json',
          'Accept': 'audio/mpeg',
        },
        body: requestBody,
        timeoutMs: DEFAULT_HTTP_TIMEOUT_MS,
        maxRetries: 3,
      }
    );
  }

  return finishVoiceover(audioBuffer, wordTimings);
}

async function finishVoiceover(audioBuffer: Buffer, wordTimings: WordTiming[]): Promise<VoiceoverResult> {
  // ── 1a: Save raw TTS output ──────────────────────────────────────────────
  const rawAudioPath = join(TMP, 'voiceover-raw.mp3');
  writeFileSync(rawAudioPath, audioBuffer);
  let rawDuration = getMediaDuration(rawAudioPath);

  // ── 1a': Trim any stray syllable after the last scripted word ───────────
  const tailCut = tailTrimPoint(wordTimings, rawDuration);
  if (tailCut !== undefined) {
    const untrimmed = join(TMP, 'voiceover-raw-untrimmed.mp3');
    copyFileSync(rawAudioPath, untrimmed);
    execFileSync('ffmpeg', [
      '-v', 'error', '-y', '-i', untrimmed,
      '-af', `atrim=end=${tailCut},afade=t=out:st=${Math.max(0, tailCut - TAIL_FADE_SECONDS)}:d=${TAIL_FADE_SECONDS}`,
      rawAudioPath,
    ]);
    console.log(`         tail trim: ${(rawDuration - tailCut).toFixed(2)}s after the last word removed (cut at ${tailCut}s)`);
    rawDuration = getMediaDuration(rawAudioPath);
  }
  console.log(`         raw saved: ${rawAudioPath}  (${rawDuration.toFixed(1)}s)`);

  // ── 1b: Audio post-processing — EQ + LUFS normalisation ───────────────────
  const processedPath = processAudio(rawAudioPath);

  // ── 1b': Segment-anchored narration (narration_timing: "anchored") ─────────
  let voicePath = processedPath;
  let voiceDuration = rawDuration;
  const anchorPlan = getConfig().plan.narrationTiming === 'anchored'
    ? planSegmentAnchors(
        getConfig().plan.narrationSegments.map((s) => ({ text: s.text, startSecs: s.timestampStartSeconds ?? 0 })),
        wordTimings,
        getMediaDuration(processedPath),
        getConfig().plan.targetDurationSeconds ?? 45,
        { leadSecs: leadsForTransitions(resolveTransitions(getConfig().plan.transitions, getConfig().plan.narrationSegments.length)) },
      )
    : undefined;
  if (getConfig().plan.narrationTiming === 'anchored' && !anchorPlan) {
    console.warn('         [WARN] narration_timing anchored, but word timings do not match the sections; keeping the continuous read');
  }
  if (anchorPlan) {
    const anchoredPath = join(TMP, 'voiceover-anchored.mp3');
    execFileSync('ffmpeg', [
      '-v', 'error', '-y', '-i', processedPath,
      '-filter_complex', buildAnchorFilter(anchorPlan),
      '-map', '[out]', '-ar', '44100', '-b:a', '192k', anchoredPath,
    ]);
    voicePath = anchoredPath;
    voiceDuration = getMediaDuration(anchoredPath);
    wordTimings = anchorPlan.words;

    // End rule: end a short beat after the last word instead of at the fixed length.
    const plan = getConfig().plan;
    const segs = plan.narrationSegments;
    const lastWord = anchorPlan.words[anchorPlan.words.length - 1];
    const lastStart = segs[segs.length - 1]?.timestampStartSeconds;
    if (plan.endTailSecs !== undefined && lastWord && lastStart !== undefined) {
      const fullSecs = anchorPlan.totalSecs;
      const endSecs = reelEndSecs({
        lastWordEndSecs: lastWord.endSeconds,
        lastWindowStartSecs: lastStart,
        fullSecs,
        tailSecs: plan.endTailSecs,
        endTitleStartSecs: plan.endTitle?.startSecs,
      });
      if (endSecs < fullSecs) {
        const trimmedPath = join(TMP, 'voiceover-anchored-end.mp3');
        execFileSync('ffmpeg', ['-v', 'error', '-y', '-i', voicePath, '-af', 'apad', '-t', String(endSecs), '-ar', '44100', '-b:a', '192k', trimmedPath]);
        voicePath = trimmedPath;
        voiceDuration = getMediaDuration(trimmedPath);
        reelEnd = { endSecs, fullSecs };
        console.log(`         end rule: last word at ${lastWord.endSeconds.toFixed(2)}s, reel ends at ${endSecs}s (was ${fullSecs}s)`);
      }
    }
    console.log(
      `         anchored narration: ${anchorPlan.cuts.map((c) => `[${c.index}] @${c.dstStartSecs.toFixed(2)}s`).join(' ')} → ${voiceDuration.toFixed(1)}s`,
    );
  }

  // Keep the narration on its own (no music, no effects): music swaps and voice fit use it.
  copyFileSync(voicePath, join(TMP, 'voiceover_clean.mp3'));
  console.log(`         clean narration: ${join(TMP, 'voiceover_clean.mp3')}`);

  // ── 1c: Ambient music layer (ElevenLabs SFX / local file / optional) ──────
  const withMusic = await mixMusicUnderVoice(voicePath, voiceDuration);

  // ── 1d: Opening sound event (opening_audio.sound_event), if the reel has one ──
  const withOpening = await addOpeningSoundEvent(withMusic, getConfig().plan.openingAudio);

  // ── 1e: Timed sound effects (sound_events), if the reel has any ──
  const finalAudioSource = await addTimedSoundEvents(withOpening, getConfig().plan.soundEvents);

  // Normalise to the canonical output filename the rest of the pipeline expects.
  const audioPath = join(TMP, 'voiceover.mp3');
  copyFileSync(finalAudioSource, audioPath);

  const finalDuration = getMediaDuration(audioPath);
  console.log(`         final : ${audioPath}  (${finalDuration.toFixed(1)}s)`);

  return { audioPath, wordTimings };
}

// ── Step 2: Runway Gen-4 video ────────────────────────────────────────────

/** Formats seconds as M:SS for display. */
function formatTimestamp(secs: number): string {
  const m = Math.floor(secs / 60);
  const s = Math.floor(secs % 60);
  return `${m}:${String(s).padStart(2, '0')}`;
}

async function generateRunwayClip(scene: ReelScenePlan, totalClips: number): Promise<string> {
  const { runwayKey } = getConfig();
  const clipLabel = `clip ${scene.clipIndex + 1}/${totalClips}`;
  let lastReason = `Runway task timed out after ${RUNWAY_TIMEOUT_MS / 1000}s`;

  for (let taskAttempt = 1; taskAttempt <= RUNWAY_MAX_TASK_ATTEMPTS; taskAttempt++) {
    console.log(
      `         ${clipLabel}: requesting ${i2vClips.get(scene.clipIndex)?.duration ?? scene.clipDuration}s for "${limitWords(scene.narrationChunk, 14)}"` +
      ` (attempt ${taskAttempt}/${RUNWAY_MAX_TASK_ATTEMPTS})`
    );
    const i2v = i2vClips.get(scene.clipIndex);
    if (i2v) console.log(`         ${clipLabel}: image-to-video (${i2v.model}) from ${i2v.image}`);
    const { id } = await requestJson<{ id: string }>(`https://api.dev.runwayml.com/v1/${i2v ? 'image_to_video' : 'text_to_video'}`, {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${runwayKey}`,
        'Content-Type': 'application/json',
        'X-Runway-Version': '2024-11-06',
      },
      body: JSON.stringify({
        promptText: scene.promptText,
        model: i2v ? i2v.model : 'gen4.5',
        ratio: '720:1280',
        duration: i2v?.duration ?? scene.clipDuration,
        ...(i2v ? { promptImage: imageDataUri(i2v.image, readFileSync(i2v.image)) } : {}),
      }),
      timeoutMs: DEFAULT_HTTP_TIMEOUT_MS,
      maxRetries: 3,
    });
    console.log(`         ${clipLabel}: task id ${id}`);

    const deadline = Date.now() + RUNWAY_TIMEOUT_MS;
    let pollAttempt = 0;
    let previousStatus: string | undefined;

    while (Date.now() < deadline) {
      await sleep(getRunwayPollDelayMs(previousStatus));
      pollAttempt++;

      const task = await requestJson<{
        status:   string;
        output?:  string[];
        failure?: string;
      }>(`https://api.dev.runwayml.com/v1/tasks/${id}`, {
        headers: {
          'Authorization': `Bearer ${runwayKey}`,
          'X-Runway-Version': '2024-11-06',
        },
        timeoutMs: DEFAULT_HTTP_TIMEOUT_MS,
        maxRetries: 3,
      });

      previousStatus = task.status;
      console.log(`         ${clipLabel} [${pollAttempt}] ${task.status}`);

      if (task.status === 'SUCCEEDED') {
        const videoUrl = task.output?.[0];
        if (!videoUrl) throw new Error(
          `Runway task ${id} succeeded but returned no output URL — this may indicate an API response change or incomplete generation`
        );

        const videoPath = join(TMP, `runway-${String(scene.clipIndex + 1).padStart(2, '0')}.mp4`);
        const clipBuffer = await requestBuffer(videoUrl, {
          timeoutMs: DEFAULT_HTTP_TIMEOUT_MS,
          maxRetries: 3,
        });
        writeFileSync(videoPath, clipBuffer);
        console.log(`         ${clipLabel}: saved ${videoPath}`);
        return videoPath;
      }

      if (task.status === 'FAILED' || task.status === 'CANCELLED') {
        lastReason = task.failure ?? `Runway task ${id} ended with status ${task.status}`;
        break;
      }
    }

    if (Date.now() >= deadline) {
      lastReason = `Runway task ${id} remained ${previousStatus ?? 'RUNNING'} after ${RUNWAY_TIMEOUT_MS / 1000}s`;
    }

    if (taskAttempt < RUNWAY_MAX_TASK_ATTEMPTS) {
      const retryDelayMs = getRunwayRetryDelayMs(taskAttempt);
      console.log(`         ${clipLabel}: retrying after ${Math.round(retryDelayMs / 1000)}s (${lastReason})`);
      await sleep(retryDelayMs);
    }
  }

  throw new Error(
    `Runway clip ${scene.clipIndex + 1}/${totalClips} failed after ${RUNWAY_MAX_TASK_ATTEMPTS} attempts: ${lastReason}`
  );
}

function stitchVideoClips(clipPaths: string[]): string {
  if (clipPaths.length === 0) throw new Error('No Runway clips were generated for stitching');

  const uniqueId = randomUUID();
  const listPath = join(TMP, `runway-concat-${uniqueId}.txt`);
  const stitchedPath = join(TMP, `runway-stitched-${uniqueId}.mp4`);
  const resolvedTmpPrefix = `${resolve(TMP)}/`;

  const listFile = clipPaths.map(path => {
    const resolvedPath = resolve(path).replace(/\\/g, '/');
    const safePathPattern = /^[A-Za-z0-9._/:-]+$/;
    if (
      /[\r\n]/.test(resolvedPath) ||
      !resolvedPath.startsWith(resolvedTmpPrefix.replace(/\\/g, '/')) ||
      !resolvedPath.endsWith('.mp4') ||
      !safePathPattern.test(resolvedPath)
    ) {
      throw new Error(`Unsafe clip path for ffmpeg concat list: ${path}`);
    }
    return `file '${resolvedPath}'`;
  }).join('\n');

  writeFileSync(listPath, `${listFile}\n`);
  console.log('         stitching clips with ffmpeg concat…');

  try {
    execSync(
      `ffmpeg -y -f concat -safe 0 -i "${listPath}" -c copy "${stitchedPath}"`,
      { stdio: 'inherit' }
    );
  } catch (err) {
    throw new Error(`Failed to stitch Runway clips with ffmpeg: ${(err as Error).message}`);
  }

  console.log(`         stitched: ${stitchedPath}`);
  return stitchedPath;
}

async function generateRunwayClipsBounded(scenePlan: ReelScenePlan[], only?: number[]): Promise<string[]> {
  const { runwayConcurrency: concurrency } = getConfig();
  const checkpoint = loadClipCheckpoint();
  const clipPaths = new Array<string>(scenePlan.length);

  // Pre-fill any clips that already completed in a previous run
  for (const [idxStr, cachedPath] of Object.entries(checkpoint)) {
    const idx = Number(idxStr);
    if (idx < scenePlan.length && existsSync(cachedPath)) {
      console.log(`         RESUME clip ${idx + 1}/${scenePlan.length}: loaded from checkpoint, skipping Runway`);
      clipPaths[idx] = cachedPath;
    }
  }

  let nextIndex = 0;
  console.log(`         runway concurrency: ${concurrency}`);

  async function worker(): Promise<void> {
    while (true) {
      const currentIndex = nextIndex;
      nextIndex += 1;
      if (currentIndex >= scenePlan.length) return;
      if (clipPaths[currentIndex]) continue; // already loaded from checkpoint
      if (only && !only.includes(currentIndex)) continue; // ONLY_CLIPS: not selected, never sent to Runway
      const scene = scenePlan[currentIndex];
      const path = await generateRunwayClip(scene, scenePlan.length);
      saveClipCheckpoint(currentIndex, path);
      clipPaths[currentIndex] = path;
    }
  }

  const workers = Array.from(
    { length: Math.min(concurrency, scenePlan.length) },
    () => worker()
  );
  await Promise.all(workers);

  return clipPaths;
}

async function generateVideo(
  audioDurationSecs: number,
): Promise<{ videoPath: string; sceneTimeline: SceneAllocationEntry[]; selectionOnly?: boolean }> {
  console.log('  [2/4] Generating video via Runway Gen-4 Turbo…');
  const { plan } = getConfig();
  if (plan.targetDurationSeconds !== undefined && plan.targetDurationSeconds < audioDurationSecs) {
    console.log(
      `         target ${plan.targetDurationSeconds}s is shorter than narration ${audioDurationSecs.toFixed(1)}s; preserving full narration length`
    );
  }

  const scenePlan = planNarrationScenes(plan.script, plan.prompt, audioDurationSecs, {
    targetDurationSecs: plan.targetDurationSeconds,
    ...(plan.narrationTiming === 'anchored' ? { clipCount: plan.narrationSegments.length } : {}),
    narrationSegments: plan.narrationSegments,
    character: plan.character,
    material: plan.material,
  });
  // I2V_PLAN: listed clips start from an approved still; their prompt is motion only.
  if (process.env.I2V_PLAN) {
    i2vClips = parseI2vPlan(JSON.parse(readFileSync(process.env.I2V_PLAN, 'utf8')), process.env.REEL_ID ?? '', scenePlan.length);
    for (const [idx, c] of i2vClips) {
      if (!existsSync(c.image)) throw new Error(`I2V_PLAN: clip ${idx + 1} image ${c.image} not found`);
      scenePlan[idx] = { ...scenePlan[idx], promptText: c.prompt };
    }
    console.log(`   I2V_PLAN: clip(s) ${[...i2vClips.keys()].map((i) => i + 1).join(', ')} start from approved stills`);
  }
  const sceneTimeline = buildSceneTimeline(scenePlan, plan.narrationSegments);
  const durations = scenePlan.map(scene => scene.clipDuration);
  const plannedVisualSecs = durations.reduce((sum, d) => sum + d, 0);

  // VOICE_ONLY=1: never call Runway. Every clip must already be cached (or
  // preset); otherwise stop before spending anything.
  if (process.env.VOICE_ONLY === '1') {
    const cp = loadClipCheckpoint();
    const missing = scenePlan
      .map((_, idx) => idx)
      .filter((idx) => !cp[idx] || !existsSync(cp[idx]));
    if (missing.length) {
      throw new Error(
        `VOICE_ONLY: clip(s) ${missing.map((i) => i + 1).join(', ')} are not cached; refusing to generate video.`,
      );
    }
  }

  // ONLY_CLIPS=2 (or 2,5): generate just those clips, then stop (see lib/clip-selection.ts).
  const only = parseOnlyClips(process.env.ONLY_CLIPS, scenePlan.length);
  if (only && process.env.VOICE_ONLY === '1') {
    throw new Error('ONLY_CLIPS and VOICE_ONLY cannot be combined');
  }
  if (only) {
    console.log(`   ONLY_CLIPS: generating clip(s) ${only.map((i) => i + 1).join(', ')} only; the run stops after generation`);
  }

  // Preflight Runway credit check — only for clips that will actually be generated.
  try {
    const preflightCheckpoint = loadClipCheckpoint();
    const uncachedScenes = clipsToGenerate(
      scenePlan.length,
      (idx) => Boolean(preflightCheckpoint[idx]) && existsSync(preflightCheckpoint[idx]),
      only,
    ).map((idx) => scenePlan[idx]);
    if (uncachedScenes.length === 0) {
      console.log(`   preflight: all ${scenePlan.length} clips found in checkpoint — skipping Runway credit check`);
    } else {
      const costOf = (scenes: typeof uncachedScenes) => i2vClips.size
        ? scenes.reduce((n, sc) => n + clipCostCredits(sc.clipDuration, i2vClips.get(sc.clipIndex)), 0)
        : estimateRunwayCostCredits(scenes);
      const runCost = costOf(uncachedScenes);
      // Production rule 1 (lib/production-rules.ts): from 037, cover every clip the reel still needs.
      const remainingScenes = clipsToGenerate(
        scenePlan.length,
        (idx) => Boolean(preflightCheckpoint[idx]) && existsSync(preflightCheckpoint[idx]),
        undefined,
      ).map((idx) => scenePlan[idx]);
      const budget = preflightBudget(process.env.REEL_ID ?? '', runCost, costOf(remainingScenes), process.env.ALLOW_PARTIAL_BUDGET === '1');
      const balance = await checkRunwayCreditBalance(process.env.RUNWAY_API_KEY ?? '');
      console.log(
        `   preflight: Runway credits balance=${balance}, estimated cost=${runCost} for ${uncachedScenes.length}/${scenePlan.length} uncached clip(s)` +
          (budget.scope === 'reel' ? `; whole reel still needs ${budget.cost} (production rule 1)` : ''),
      );
      assertSufficientRunwayCredits(balance, budget.cost);
    }
  } catch (err) {
    const msg = err instanceof Error ? err.message : String(err);
    throw new Error(`Runway credit preflight failed: ${msg}`);
  }
  console.log(
    `         narration ${audioDurationSecs.toFixed(1)}s, target ${plan.targetDurationSeconds ?? 'auto'}s, planned visual target up to ${MAX_REEL_SECS}s, plan: ${durations.join(' + ')} = ${plannedVisualSecs}s`
  );

  // Emit resolved allocation plan — one line per clip with per-segment detail.
  sceneTimeline.forEach(entry => {
    const tsRange = entry.timestampStartSeconds !== undefined && entry.timestampEndSeconds !== undefined
      ? ` | ${formatTimestamp(entry.timestampStartSeconds)}–${formatTimestamp(entry.timestampEndSeconds)}`
      : '';
    const intendedStr = entry.intendedNarrationDurationSecs !== undefined
      ? `, intended ${entry.intendedNarrationDurationSecs.toFixed(1)}s`
      : '';
    console.log(
      `         scene ${entry.clipIndex + 1}/${sceneTimeline.length}: ${entry.clipDuration}s clip${tsRange} — narration ~${entry.estimatedNarrationSecs.toFixed(1)}s${intendedStr}`
    );
    if (entry.coveredSegments.length > 0) {
      const segSummary = entry.coveredSegments.map(seg => {
        const segTs = seg.timestampStartSeconds !== undefined && seg.timestampEndSeconds !== undefined
          ? ` (${formatTimestamp(seg.timestampStartSeconds)}–${formatTimestamp(seg.timestampEndSeconds)}${seg.intendedDurationSecs !== undefined ? `, ${seg.intendedDurationSecs.toFixed(1)}s` : ''})`
          : '';
        return `[${seg.segmentIndex}] "${limitWords(seg.text, 8)}"${segTs}`;
      }).join(' · ');
      console.log(`           covers   : ${segSummary}`);
    }
    console.log(`           narration: ${entry.narrationText}`);
    console.log(`           prompt   : ${entry.promptText}`);
  });

  const clipPaths = await generateRunwayClipsBounded(scenePlan, only);
  if (only) {
    console.log(`   ONLY_CLIPS: done; clip(s) ${only.map((i) => i + 1).join(', ')} saved to the checkpoint (no stitch, no final upload)`);
    return { videoPath: '', sceneTimeline, selectionOnly: true };
  }

  // narration_timing "anchored": every clip fills exactly its section window,
  // plus half of any dissolve it shares with a neighbour (lib/transitions.ts).
  let stitchedPath: string;
  if (plan.narrationTiming === 'anchored') {
    const windows = scenePlan.map((scene) =>
      scene.timestampStartSeconds !== undefined && scene.timestampEndSeconds !== undefined
        ? scene.timestampEndSeconds - scene.timestampStartSeconds
        : scene.clipDuration,
    );
    // End rule: the last shot ends with the reel (lib/end-tail.ts).
    if (reelEnd) windows.splice(0, windows.length, ...trimLastWindow(windows, reelEnd.fullSecs, reelEnd.endSecs));
    const boundary = resolveTransitions(plan.transitions, scenePlan.length);
    const kinds = resolveTransitionKinds(plan.transitions, scenePlan.length);
    const lengths = clipLengthsWithTransitions(windows, boundary);
    const sources = resolveClipSource(plan.clipSource, scenePlan.length);
    const grades = resolveClipGrade(plan.clipGrade, scenePlan.length);
    const conformed = clipPaths.map((clipPath, idx) => {
      const out = join(TMP, `conformed-${String(idx + 1).padStart(2, '0')}.mp4`);
      const src = getMediaDuration(clipPath);
      const win = sources.get(idx);
      if (win) console.log(`         clip ${idx + 1}: using ${win.start}-${win.end}s of the clip (clip_source_seconds)`);
      execFileSync('ffmpeg', [
        '-v', 'error', '-y', '-i', clipPath, '-an',
        '-vf', [conformClipFilter(src, lengths[idx], 24, win ? { ...win, maxSlow: CLIP_SOURCE_MAX_SLOW } : undefined), clipGradeFilter(grades.get(idx + 1))].filter(Boolean).join(','),
        '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', out,
      ]);
      if (grades.has(idx + 1)) console.log(`         clip ${idx + 1}: grade ${JSON.stringify(grades.get(idx + 1))} (clip_grade)`);
      console.log(`         clip ${idx + 1}: conformed to ${lengths[idx]}s (window ${windows[idx]}s, was ${src.toFixed(2)}s)`);
      return out;
    });
    if (boundary.some((d) => d > 0)) {
      stitchedPath = join(TMP, 'stitched-transitions.mp4');
      execFileSync('ffmpeg', [
        '-v', 'error', '-y',
        ...conformed.flatMap((p) => ['-i', p]),
        '-filter_complex', buildTransitionGraph(lengths, boundary, kinds),
        '-map', '[vout]', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p', stitchedPath,
      ]);
      console.log(`         transitions: ${boundary.map((d, i) => `${i + 1}→${i + 2} ${d > 0 ? `${kinds[i].startsWith('custom') ? 'dip' : kinds[i]} ${d}s` : 'cut'}`).join(', ')}`);
    } else {
      stitchedPath = stitchVideoClips(conformed);
    }
  } else {
    stitchedPath = stitchVideoClips(clipPaths);
  }
  const stitchedDuration = getMediaDuration(stitchedPath);
  console.log(`         stitched duration: ${stitchedDuration.toFixed(1)}s`);
  if (plan.loopLight) {
    // Light match across the loop point, on the picture only (captions are burned later).
    const [w, h] = execFileSync('ffprobe', ['-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', stitchedPath])
      .toString().trim().split(',').map(Number);
    const lit = join(TMP, 'stitched-loop-light.mp4');
    execFileSync('ffmpeg', [
      '-v', 'error', '-y', '-i', stitchedPath,
      '-filter_complex', loopLightFilter(plan.loopLight, stitchedDuration, w, h),
      '-map', '[vout]', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p', lit,
    ]);
    const l = plan.loopLight;
    console.log(`         loop light: ${l.colorHex} at ${l.strength}, last ${l.tailSecs}s into first ${l.headSecs}s`);
    return { videoPath: lit, sceneTimeline };
  }
  return { videoPath: stitchedPath, sceneTimeline };
}

// ── Step 3: FFmpeg merge ──────────────────────────────────────────────────

function mergeAudioVideo(audioPath: string, videoPath: string): string {
  console.log('  [3/4] Merging audio + video…');

  const outputPath = join(TMP, 'final.mp4');

  // -shortest trims output to whichever stream ends first for clean overlap.
  try {
    execSync(
      `ffmpeg -y -i "${videoPath}" -i "${audioPath}" ` +
      `-map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 192k -shortest "${outputPath}"`,
      { stdio: 'inherit' }
    );
  } catch (err) {
    throw new Error(`Failed to merge audio/video with ffmpeg: ${(err as Error).message}`);
  }

  const finalDuration = getMediaDuration(outputPath);
  console.log(`         merged: ${outputPath} (${finalDuration.toFixed(1)}s)`);
  return outputPath;
}


// ── Step 3b: Brand identity overlay ──────────────────────────────────────

function applyBrandOverlay(videoPath: string, plan: ResolvedProductionPlan): string {
  if (plan.brand !== 'Sankofa Family Medicine') return videoPath;

  console.log('  [3b] Applying SFM brand identity overlay…');

  const birdPath = join(process.cwd(), 'remotion/public/SFM_COMETTRANS_bird.png');
  if (!existsSync(birdPath)) {
    console.warn(`         [WARN] SFM bird PNG not found at ${birdPath} — skipping overlay`);
    return videoPath;
  }

  const outputPath = join(TMP, 'final_branded.mp4');

  try {
    // Scale bird to 280×280px, composite centered over video, copy audio stream untouched
    execSync(
      `ffmpeg -y -i "${videoPath}" -i "${birdPath}" ` +
      `-filter_complex "[1:v]scale=100:100,format=rgba,colorchannelmixer=aa=0.75[bird];[0:v][bird]overlay=(W-w-32):(H-h-160):format=auto" ` +
      `-c:a copy "${outputPath}"`,
      { stdio: 'inherit' }
    );
  } catch (err) {
    throw new Error(`Failed to apply SFM brand overlay: ${(err as Error).message}`);
  }

  const duration = getMediaDuration(outputPath);
  console.log(`         branded: ${outputPath} (${duration.toFixed(1)}s)`);
  return outputPath;
}

// ── Step 3c: Subtitle burn-in ─────────────────────────────────────────────

/**
 * Burns the styled .ass subtitles into the video. Instagram ignores sidecar
 * subtitle files, and the large majority of reels are watched muted — burned
 * captions are the only ones viewers actually see.
 *
 * Re-encodes video once (libx264, crf 18 — visually lossless); audio is
 * stream-copied. Spec authors can opt out with "burn_in": false inside
 * subtitle_config. Brand fonts can be vendored in assets/fonts/ so libass
 * resolves the configured font without a system install.
 */
function burnSubtitles(videoPath: string, artifacts: SubtitleArtifacts, plan: ResolvedProductionPlan): string {
  const { assPath, cues } = artifacts;
  if (!assPath) return videoPath;

  const subtitleConfig = plan.subtitles && typeof plan.subtitles === 'object' && !Array.isArray(plan.subtitles)
    ? plan.subtitles as Record<string, unknown>
    : undefined;
  if (subtitleConfig?.burn_in === false) {
    console.log('  [3c] Subtitle burn-in disabled by spec (burn_in: false) — sidecar only');
    return videoPath;
  }

  console.log('  [3c] Burning subtitles into video…');

  // Caption law (CAPTIONS.md): a soft scrim behind any cue that lands on a bright background.
  // A bright film can opt for a contact shadow instead (subtitle_config.backing, CAPTIONS.md).
  if (plan.finish.subtitleLayout === 'readable' && cues?.length && subtitleConfig?.backing === 'contact_shadow') {
    console.log('         caption backing: contact shadow (no scrim)');
  } else if (plan.finish.subtitleLayout === 'readable' && cues?.length) {
    const bands = measureCueBands(videoPath, cues);
    for (const b of bands) {
      console.log(`         caption band ${b.start.toFixed(2)}s: luminance ${b.luminance.toFixed(3)}${b.opacity ? `, scrim ${Math.round(b.opacity * 100)}%` : ''}`);
    }
    writeFileSync(assPath, withScrims(readFileSync(assPath, 'utf8'), bands));
  }

  if (/['\r\n]/.test(assPath)) {
    throw new Error(`Unsafe subtitle path for ffmpeg filter: ${assPath}`);
  }

  // ffmpeg filtergraph on Windows: backslashes are escape chars and ':' is a delimiter.
  // Convert to forward slashes and escape the drive letter colon (C: → C\:).
  const toFfmpegFilterPath = (p: string) =>
    p.replace(/\\/g, '/').replace(/^([A-Za-z]):/, '$1\\:');

  const fontsDir = join(process.cwd(), 'assets', 'fonts');
  const fontsArg = existsSync(fontsDir) && !/['\r\n]/.test(fontsDir)
    ? `:fontsdir='${toFfmpegFilterPath(fontsDir)}'`
    : '';
  if (!fontsArg) {
    console.log('         no assets/fonts directory — libass will fall back to a system font if the configured font is unavailable');
  }

  const outputPath = join(TMP, 'final_subtitled.mp4');

  try {
    execSync(
      `ffmpeg -y -i "${videoPath}" ` +
      `-vf "${outputScaleFilter(plan.finish)}ass='${toFfmpegFilterPath(assPath)}'${fontsArg}" ` +
      `-c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -c:a copy "${outputPath}"`,
      { stdio: 'inherit' }
    );
  } catch (err) {
    throw new Error(`Subtitle burn-in failed: ${(err as Error).message}`);
  }

  const duration = getMediaDuration(outputPath);
  console.log(`         subtitled: ${outputPath} (${duration.toFixed(1)}s)${plan.finish.output === '1080x1920' ? ' at 1080x1920' : ''}`);
  normalizeLoudnessInPlace(outputPath, plan);
  return outputPath;
}

/**
 * finish.loudness_lufs: two-pass loudnorm on the finished reel's audio
 * (video stream copied). Overwrites the file so the workflow's upload step
 * picks it up unchanged.
 */
function normalizeLoudnessInPlace(videoPath: string, plan: ResolvedProductionPlan): void {
  const target = plan.finish.loudnessLufs;
  if (target === undefined) return;
  const measure = spawnSync('ffmpeg', [
    '-hide_banner', '-nostats', '-i', videoPath,
    '-af', `loudnorm=I=${target}:TP=-1:LRA=11:print_format=json`, '-f', 'null', '-',
  ], { encoding: 'utf8' });
  if (measure.status !== 0) throw new Error(`loudness measurement failed: ${measure.stderr.slice(-300)}`);
  const m = parseLoudnormJson(measure.stderr);
  const tmpOut = videoPath.replace(/\.mp4$/, '.loudnorm.mp4');
  execFileSync('ffmpeg', [
    '-v', 'error', '-y', '-i', videoPath,
    '-c:v', 'copy', '-af', loudnormApplyFilter(target, m),
    '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', tmpOut,
  ]);
  renameSync(tmpOut, videoPath);
  console.log(`         loudness: ${m.input_i} → ${target} LUFS (true peak ≤ -1 dBTP)`);
}

// ── Step 4: GitHub Release upload ─────────────────────────────────────────

interface GitHubReleaseAsset {
  id: number;
  name: string;
  browser_download_url: string;
}

interface GitHubRelease {
  id: number;
  upload_url: string;
  assets: GitHubReleaseAsset[];
}

function githubHeaders(token: string): Record<string, string> {
  return {
    'Authorization': `token ${token}`,
    'Content-Type': 'application/json',
    'Accept': 'application/vnd.github.v3+json',
  };
}

async function uploadReleaseAsset(
  release: GitHubRelease,
  token: string,
  repo: string,
  assetName: string,
  contentType: string,
  content: Buffer
): Promise<string> {
  const existing = release.assets.find(asset => asset.name === assetName);
  if (existing) {
    await requestText(
      `https://api.github.com/repos/${repo}/releases/assets/${existing.id}`,
      {
        method: 'DELETE',
        headers: githubHeaders(token),
        timeoutMs: DEFAULT_HTTP_TIMEOUT_MS,
        maxRetries: 3,
      }
    );
  }

  const uploadUrl = release.upload_url.replace('{?name,label}', `?name=${encodeURIComponent(assetName)}`);
  const uploaded = await requestJson<GitHubReleaseAsset>(uploadUrl, {
    method: 'POST',
    headers: {
      'Authorization': `token ${token}`,
      'Content-Type': contentType,
      'Accept': 'application/vnd.github.v3+json',
    },
    body: new Uint8Array(content),
    timeoutMs: DEFAULT_HTTP_TIMEOUT_MS,
    maxRetries: 3,
  });
  return uploaded.browser_download_url;
}

async function getOrCreateManagedRelease(
  token: string,
  repo: string,
  releaseTag: string,
  releaseName: string
): Promise<GitHubRelease> {
  const releases = await requestJson<Array<GitHubRelease & { tag_name: string }>>(
    `https://api.github.com/repos/${repo}/releases?per_page=30`,
    {
      headers: githubHeaders(token),
      timeoutMs: DEFAULT_HTTP_TIMEOUT_MS,
      maxRetries: 3,
    }
  );

  const existing = releases.find(release => release.tag_name === releaseTag);
  if (existing) return existing;

  return requestJson<GitHubRelease>(`https://api.github.com/repos/${repo}/releases`, {
    method: 'POST',
    headers: githubHeaders(token),
    body: JSON.stringify({
      tag_name: releaseTag,
      name: releaseName,
      body: 'Managed prerelease for latest NDCH Dreamforge artifacts',
      draft: false,
      prerelease: true,
    }),
    timeoutMs: DEFAULT_HTTP_TIMEOUT_MS,
    maxRetries: 3,
  });
}

async function uploadToGitHubRelease(videoPath: string, subtitlePath?: string): Promise<{ videoUrl: string; subtitleUrl?: string }> {
  console.log('  [4/4] Uploading to GitHub Release…');
  const { githubToken, releaseRepo, releaseTag, releaseName } = getConfig();

  const release = await getOrCreateManagedRelease(githubToken, releaseRepo, releaseTag, releaseName);
  const timestamp = new Date().toISOString().replace(/[:.]/g, '-');
  const videoUrl = await uploadReleaseAsset(
    release,
    githubToken,
    releaseRepo,
    `reel-${timestamp}.mp4`,
    'video/mp4',
    readFileSync(videoPath)
  );

  let subtitleUrl: string | undefined;
  if (subtitlePath) {
    subtitleUrl = await uploadReleaseAsset(
      release,
      githubToken,
      releaseRepo,
      `reel-${timestamp}.srt`,
      'application/x-subrip',
      readFileSync(subtitlePath)
    );
  }

  console.log(`         url: ${videoUrl}`);
  if (subtitleUrl) console.log(`         subtitles: ${subtitleUrl}`);
  return { videoUrl, subtitleUrl };
}

function formatSrtTimestamp(seconds: number, contextLabel: string): string {
  if (seconds < 0) {
    throw new Error(`Subtitle timestamp cannot be negative (${contextLabel}): ${seconds}`);
  }
  const totalMillis = Math.round(seconds * 1000);
  const hrs = Math.floor(totalMillis / 3_600_000);
  const mins = Math.floor((totalMillis % 3_600_000) / 60_000);
  const secs = Math.floor((totalMillis % 60_000) / 1000);
  const millis = totalMillis % 1000;
  return `${String(hrs).padStart(2, '0')}:${String(mins).padStart(2, '0')}:${String(secs).padStart(2, '0')},${String(millis).padStart(3, '0')}`;
}

function buildSubtitleCues(
  plan: ResolvedProductionPlan,
  sceneTimeline: SceneAllocationEntry[],
  wordTimings: WordTiming[]
): SubtitleCue[] {
  // Preferred: exact word timings from the ElevenLabs alignment.
  if (wordTimings.length > 0) {
    const timedCues = buildCuesFromWordTimings(
      wordTimings,
      plan.finish.subtitleLayout === 'safe_zone' || plan.finish.subtitleLayout === 'readable'
        ? { maxWordsPerCue: SAFE_ZONE_MAX_WORDS_PER_CUE }
        : undefined,
    );
    if (timedCues.length > 0) return timedCues;
  }

  // Next: hand-authored segment timestamps from the reel spec.
  const cuesFromSegments = plan.narrationSegments
    .map(segment => ({
      startSeconds: segment.timestampStartSeconds,
      endSeconds: segment.timestampEndSeconds,
      text: normalizeWhitespace(segment.text),
    }))
    .filter((cue): cue is SubtitleCue =>
      cue.startSeconds !== undefined &&
      cue.endSeconds !== undefined &&
      cue.endSeconds > cue.startSeconds &&
      cue.text.length > 0
    );
  if (cuesFromSegments.length > 0) return cuesFromSegments;

  // Last resort: estimated timing from the scene timeline.
  return buildFallbackSubtitleCues(sceneTimeline);
}

interface SubtitleArtifacts {
  srtPath?: string;
  assPath?: string;
  cues?: SubtitleCue[];
}

function writeSubtitleArtifacts(
  plan: ResolvedProductionPlan,
  sceneTimeline: SceneAllocationEntry[],
  wordTimings: WordTiming[],
  reelSecs?: number,
): SubtitleArtifacts {
  if (!plan.subtitles || typeof plan.subtitles !== 'object') return {};
  if ((plan.subtitles as Record<string, unknown>).enabled === false) return {};

  const cues = buildSubtitleCues(plan, sceneTimeline, wordTimings);
  if (cues.length === 0) return {};

  const timingSource = wordTimings.length > 0 ? 'word-timed' : 'estimated timing';
  const timestamp = Date.now();

  const srtPath = join(TMP, `reel-subtitles-${timestamp}.srt`);
  const srt = cues
    .map((cue, index) => (
      `${index + 1}\n${formatSrtTimestamp(cue.startSeconds, `cue ${index + 1} start`)} --> ${formatSrtTimestamp(cue.endSeconds, `cue ${index + 1} end`)}\n${cue.text}\n`
    ))
    .join('\n');
  writeFileSync(srtPath, srt);
  // Spoken word timings in the same timeline, for the release gate's caption-sync check.
  if (wordTimings.length > 0) writeFileSync(srtPath.replace(/\.srt$/, '.words.json'), JSON.stringify(wordTimings));
  console.log(`  subtitles srt : ${srtPath} (${cues.length} cues, ${timingSource})`);

  const style = parseSubtitleStyle(plan.subtitles, plan.finish.subtitleLayout);
  const assPath = join(TMP, `reel-subtitles-${timestamp}.ass`);
  // The end title never lands on the closing line: it waits for the last word.
  const cleared = plan.endTitle ? clearOfLastWord(plan.endTitle, wordTimings[wordTimings.length - 1]?.endSeconds) : undefined;
  // ...but never so late that it falls off the end of the reel.
  const kept = cleared ? keepOnScreen(cleared, reelSecs) : undefined;
  if (kept?.moved) {
    console.warn(`  end title     : the last word runs to the end; title pulled back to ${kept.title.startSecs}s so it is seen`);
  }
  const endTitle = kept?.title;
  const title = endTitle ? endTitleAss(
    endTitle, style.fontName, style.playResX, style.playResY,
    // A fading-out title must end on the reel's last frame; a held one can run past it.
    endTitle.fadeOutSecs > 0 && reelSecs ? reelSecs : endTitle.startSecs + 60,
  ) : undefined;
  writeFileSync(assPath, buildAssDocument(cues, style, title ? { styles: [title.style], events: [title.event] } : {}));
  if (endTitle) console.log(`  end title     : "${endTitle.text}" from ${endTitle.startSecs}s`);
  console.log(`  subtitles ass : ${assPath} (font: ${style.fontName})`);

  return { srtPath, assPath, cues };
}

// ── Main ──────────────────────────────────────────────────────────────────

/**
 * Optional, additive v2.1 pre-flight gate.
 *
 * NON-DESTRUCTIVE: the validator is version-gated — it returns `skipped: true`
 * for every non-v2.1 reel, so v1 reels are never affected. This function only
 * runs when REEL_SPEC_PATH points at a file, only reports for v2.1 reels, and
 * only HARD-FAILS when REEL_VALIDATE_STRICT=1 is explicitly set. By default it
 * is advisory (prints warnings/errors and continues), so it can never block an
 * existing pipeline run that previously worked.
 */
function runOptionalV2Preflight(reelSpecPath: string | undefined): void {
  if (!reelSpecPath || !existsSync(reelSpecPath)) return;

  let spec: unknown;
  try {
    spec = JSON.parse(readFileSync(reelSpecPath, 'utf-8'));
  } catch {
    return; // unparseable spec is handled by the resolver; don't double-report.
  }

  const result = validateCompiledReel(spec);
  if (result.skipped) return; // not a v2.1 reel — say nothing, change nothing.

  const strict = process.env.REEL_VALIDATE_STRICT === '1';
  console.log(`  v2.1 preflight: engine ${result.engineVersion} — ${result.valid ? 'PASS' : 'FAIL'}${strict ? ' (strict)' : ' (advisory)'}`);
  for (const w of result.warnings) console.log(`    ⚠ [${w.code}] ${w.message}`);
  for (const e of result.errors) console.log(`    ✗ [${e.code}] ${e.message}`);

  if (!result.valid && strict) {
    throw new Error(`v2.1 validation failed for ${reelSpecPath} (REEL_VALIDATE_STRICT=1). See errors above.`);
  }
}

async function main(): Promise<void> {
  const { plan, releaseRepo, releaseTag, releaseName, runwayConcurrency, musicPath } = getConfig();
  console.log('NDCH Vision — Reel Generator');
  console.log(`  engine config : ${plan.engineConfigPath ?? '(env only)'}`);
  console.log(`  reel spec     : ${plan.reelSpecPath ?? '(env only)'}`);
  console.log(`  release repo  : ${releaseRepo}`);
  console.log(`  release tag   : ${releaseTag}`);
  console.log(`  release name  : ${releaseName}`);
  console.log(`  runway conc.  : ${runwayConcurrency}`);
  console.log(`  music path    : ${musicPath ?? '(auto-detect: asset → ElevenLabs SFX → skip)'}`);
  console.log(`  voice         : ${DR_NKRUMAH_VOICE_ID} (hardcoded — Dr. Nkrumah)`);
  console.log(`  model         : ${plan.elevenLabs.modelId}`);
  console.log(`  style         : ${plan.selectedStyleId ?? '(none)'}`);
  console.log(`  target secs   : ${plan.targetDurationSeconds ?? '(audio-driven)'}`);
  console.log(`  segments      : ${plan.narrationSegments.length || '(auto-split from script)'}`);
  console.log(`  prompt        : ${plan.prompt.slice(0, 80)}…`);
  if (plan.musicConfig?.description) {
    console.log(`  music config  : ${plan.musicConfig.description.slice(0, 80)}…`);
  }
  if (plan.instagram.caption) {
    console.log(`  caption       : ${plan.instagram.caption.slice(0, 80)}…`);
  }

  // Optional, version-gated v2.1 pre-flight (advisory unless REEL_VALIDATE_STRICT=1).
  runOptionalV2Preflight(plan.reelSpecPath);
  console.log('');

  const voice = await generateVoiceover();
  if (plan.voiceHolds?.length) console.log('  [1b] Voice holds');
  const { audioPath, wordTimings } = applyVoiceHolds(voice.audioPath, voice.wordTimings, plan.voiceHolds ?? [], TMP);
  if (plan.voiceHolds?.length) writeHeldVoiceBack(audioPath, voice.wordTimings, plan.voiceHolds);
  const durationSecs = getMediaDuration(audioPath);

  const { videoPath, sceneTimeline, selectionOnly } = await generateVideo(durationSecs);
  if (selectionOnly) {
    console.log(`   voiceover kept at ${audioPath} for timing; selected clips are in the checkpoint`);
    return;
  }
  const mergedPath  = mergeAudioVideo(audioPath, videoPath);
  const brandedPath = applyBrandOverlay(mergedPath, plan);
  const subtitleArtifacts = writeSubtitleArtifacts(plan, sceneTimeline, wordTimings, getMediaDuration(brandedPath));
  const { srtPath: subtitlePath } = subtitleArtifacts;
  const finalPath   = burnSubtitles(brandedPath, subtitleArtifacts, plan);
  const { videoUrl: publicUrl, subtitleUrl } = await uploadToGitHubRelease(finalPath, subtitlePath);

  // Write resolved plan artifact (including scene timeline) after generation completes.
  const resolvedPlanPath = join(TMP, `resolved-plan-${Date.now()}.json`);
  writeFileSync(resolvedPlanPath, JSON.stringify({
    engineConfigPath: plan.engineConfigPath,
    reelSpecPath: plan.reelSpecPath,
    concept: plan.concept,
    selectedStyleId: plan.selectedStyleId,
    script: plan.script,
    narrationSegments: plan.narrationSegments,
    prompt: plan.prompt,
    targetDurationSeconds: plan.targetDurationSeconds,
    elevenLabs: plan.elevenLabs,
    instagram: plan.instagram,
     subtitles: plan.subtitles,
     subtitlePath,
     subtitleAssPath: subtitleArtifacts.assPath,
     subtitleTimingSource: wordTimings.length > 0 ? 'elevenlabs-word-timestamps' : 'estimated',
     subtitleUrl,
     sceneTimeline,
   }, null, 2));
  console.log(`  resolved plan : ${resolvedPlanPath}`);

  // Expose to subsequent Actions steps
  if (process.env.GITHUB_ENV) {
    appendFileSync(process.env.GITHUB_ENV, `REEL_VIDEO_URL=${publicUrl}\n`);
    appendFileSync(process.env.GITHUB_ENV, `REEL_RESOLVED_PLAN_PATH=${resolvedPlanPath}\n`);
    if (subtitlePath) {
      appendFileSync(process.env.GITHUB_ENV, `REEL_SUBTITLE_PATH=${subtitlePath}\n`);
    }
    if (subtitleUrl) {
      appendFileSync(process.env.GITHUB_ENV, `REEL_SUBTITLE_URL=${subtitleUrl}\n`);
    }
    if (plan.instagram.caption) {
      const captionEnvDelimiter = `EOF_REEL_CAPTION_${randomUUID().slice(0, 8)}`;
      appendFileSync(process.env.GITHUB_ENV, `REEL_CAPTION<<${captionEnvDelimiter}\n${plan.instagram.caption}\n${captionEnvDelimiter}\n`);
    }
    if (plan.instagram.coverFrameOffsetMs !== undefined) {
      appendFileSync(process.env.GITHUB_ENV, `REEL_THUMB_OFFSET_MS=${plan.instagram.coverFrameOffsetMs}\n`);
    }
    if (plan.instagram.shareToFeed !== undefined) {
      appendFileSync(process.env.GITHUB_ENV, `REEL_SHARE_TO_FEED=${plan.instagram.shareToFeed}\n`);
    }
  }

  console.log('');
  // Checkpoint preserved: if Instagram publish fails the next retry restores clips
  // from the GitHub Actions cache and skips Runway regeneration, saving credits.

  console.log(`✓  Reel ready → ${publicUrl}`);
}

if (process.argv[1] && resolve(process.argv[1]) === resolve(fileURLToPath(import.meta.url))) {
  main().catch(err => {
    const reason = err instanceof Error ? err.message : String(err);
    console.error('');
    console.error('✗  Reel generation failed.');
    console.error(`   Reason: ${reason}`);
    console.error('   See logs above for the failing step.');
    process.exit(1);
  });
}

/**
 * The music mix (scripts/analyze-reel-music.ts) and voice fit read /tmp/voiceover.mp3 and
 * /tmp/voiceover_clean.mp3 after this script ends. Voice holds used to change only the copy this
 * script merged, while the captions took the held timings, so every reel with holds and a music mix
 * published the voice without its pauses and the captions fell behind at each hold (031 to 035,
 * up to 2.5 s; docs/CAPTION_SYNC_AUDIT_2026-12-22.md). Both files now carry the holds.
 */
export function writeHeldVoiceBack(heldPath: string, rawTimings: WordTiming[], holds: VoiceHold[]): void {
  const voiceMp3 = join(TMP, 'voiceover.mp3');
  if (heldPath !== voiceMp3) {
    execFileSync('ffmpeg', ['-v', 'error', '-y', '-i', heldPath, '-ar', '44100', '-b:a', '192k', voiceMp3]);
  }
  const clean = join(TMP, 'voiceover_clean.mp3');
  if (!existsSync(clean)) return;
  const dir = join(TMP, 'held-clean');
  mkdirSync(dir, { recursive: true });
  const held = applyVoiceHolds(clean, rawTimings, holds, dir);
  execFileSync('ffmpeg', ['-v', 'error', '-y', '-i', held.audioPath, '-ar', '44100', '-b:a', '192k', clean]);
  console.log('         holds written back to voiceover.mp3 and voiceover_clean.mp3 (the music mix reads these)');
}
