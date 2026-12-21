import {
  type SubtitleCue,
  MIN_CUE_DURATION_SECS,
  MAX_CHARS_PER_LINE,
  wrapSubtitleText,
} from './subtitles.ts';

/**
 * Character-level alignment as returned by the ElevenLabs
 * `/v1/text-to-speech/{voice_id}/with-timestamps` endpoint.
 */
export interface ElevenLabsAlignment {
  characters: string[];
  character_start_times_seconds: number[];
  character_end_times_seconds: number[];
}

export interface WordTiming {
  word: string;
  startSeconds: number;
  endSeconds: number;
}

/** Maximum words per cue when exact word timings are available. Shorter than
 *  the estimated-timing fallback because precise cue boundaries read better
 *  in fast vertical video. */
export const MAX_WORDS_PER_TIMED_CUE = 8;

const SENTENCE_END_PATTERN = /[.!?…]['"’”)\]]*$/;
const CLAUSE_END_PATTERN = /[,;:—–]['"’”)\]]*$/;
/**
 * A pause this long (seconds) before a word starts a new cue, so a word the
 * narrator holds back (the farmer said: ... maybe) is not on screen before it
 * is spoken. Gemini review of 037 MAYBE render 10: 'maybe' showed 1.8 s early.
 */
export const PAUSE_BREAK_SECS = 0.6;
/** A cue cut by a pause stays up through the pause when the pause is at most this long. */
export const PAUSE_HOLD_MAX_SECS = 1.5;

/**
 * Collapses character-level alignment into word-level timings.
 * Whitespace characters delimit words; each word inherits the start time of
 * its first character and the end time of its last character.
 * Returns [] for malformed or mismatched alignment data so callers can fall
 * back to estimated timing instead of crashing the run.
 */
export function buildWordTimingsFromAlignment(alignment: ElevenLabsAlignment): WordTiming[] {
  const characters = alignment?.characters;
  const starts = alignment?.character_start_times_seconds;
  const ends = alignment?.character_end_times_seconds;

  if (!Array.isArray(characters) || !Array.isArray(starts) || !Array.isArray(ends)) return [];
  if (characters.length === 0) return [];
  if (starts.length !== characters.length || ends.length !== characters.length) return [];

  const words: WordTiming[] = [];
  let current = '';
  let wordStart = 0;
  let wordEnd = 0;

  const flush = (): void => {
    if (!current) return;
    if (Number.isFinite(wordStart) && Number.isFinite(wordEnd) && wordEnd >= wordStart) {
      words.push({ word: current, startSeconds: wordStart, endSeconds: wordEnd });
    }
    current = '';
  };

  for (let i = 0; i < characters.length; i++) {
    const ch = characters[i];
    if (typeof ch !== 'string' || ch.length === 0 || /^\s+$/.test(ch)) {
      flush();
      continue;
    }
    if (!current) wordStart = Number(starts[i]);
    current += ch;
    wordEnd = Number(ends[i]);
  }
  flush();

  return words;
}

export interface TimedCueOptions {
  maxWordsPerCue?: number;
  minCueDurationSecs?: number;
  maxCharsPerLine?: number;
}

/**
 * Groups word timings into subtitle cues.
 *
 * Break priority per word appended:
 *   1. Sentence-ending punctuation
 *   2. Max word count reached. A sentence longer than the max is split into
 *      even parts (7 words at max 5 -> 3 + 4, not 5 + 2), so no cue is left
 *      holding a stray word or two of the line (RUN: "Not the work / that
 *      keeps it turning.", not "Not the work that keeps / it turning.").
 *   3. Cue text would exceed two display lines
 *   4. Clause punctuation once the cue already has ≥5 words
 *
 * Cue start/end come directly from the first/last word timing, so cues are
 * frame-accurate to the narration. A minimum readable duration is enforced
 * by extending a cue's end, capped at the next cue's start (no overlap).
 */
/**
 * Word indices to break after so each sentence longer than `maxWords` splits
 * into the fewest cues, as even as possible, the longer parts last.
 */
export function balancedBreaks(words: readonly WordTiming[], maxWords: number): Set<number> {
  const out = new Set<number>();
  let start = 0;
  for (let i = 0; i < words.length; i++) {
    const last = i === words.length - 1;
    // A held pause ends a run like a sentence does (the cue builder cuts there too).
    const pause = !last && words[i + 1].startSeconds - words[i].endSeconds >= PAUSE_BREAK_SECS;
    if (!SENTENCE_END_PATTERN.test(words[i].word) && !pause && !last) continue;
    if (i - start + 1 > maxWords) for (const at of splitRun(words, start, i, maxWords)) out.add(at);
    start = i + 1;
  }
  return out;
}

/**
 * Break points for one run of words (start..end inclusive) longer than maxWords: the fewest parts,
 * or one more when that lets the lines break on commas instead of mid-phrase
 * ("sent to fight, and nine / in ten" in the 037 MAYBE review), each part at most maxWords.
 */
function splitRun(words: readonly WordTiming[], start: number, end: number, maxWords: number): number[] {
  const n = end - start + 1;
  const minParts = Math.ceil(n / maxWords);
  let best: { cost: number; cuts: number[] } | undefined;
  for (let parts = minParts; parts <= Math.min(minParts + 1, n); parts++) {
    const target = n / parts;
    // dp[k][j]: best cost of the first j words in k parts.
    const dp: { cost: number; cuts: number[] }[][] = Array.from({ length: parts + 1 }, () => []);
    dp[0][0] = { cost: 0, cuts: [] };
    for (let k = 1; k <= parts; k++) {
      for (let j = 1; j <= n; j++) {
        for (let len = 1; len <= Math.min(maxWords, j); len++) {
          const prev = dp[k - 1][j - len];
          if (!prev) continue;
          const atIdx = start + j - 1;
          const clause = j < n && CLAUSE_END_PATTERN.test(words[atIdx].word);
          const cost = prev.cost + (len - target) ** 2 - (clause ? 3 : 0) + (len === 1 ? 4 : 0) + (1e-3 * len) / k; // ties: shorter parts first
          if (!dp[k][j] || cost < dp[k][j].cost) dp[k][j] = { cost, cuts: j < n ? [...prev.cuts, atIdx] : prev.cuts };
        }
      }
    }
    const done = dp[parts][n];
    if (!done) continue;
    const total = done.cost + 2 * (parts - minParts);
    if (!best || total < best.cost) best = { cost: total, cuts: done.cuts };
  }
  return best?.cuts ?? [];
}

export function buildCuesFromWordTimings(
  words: WordTiming[],
  options?: TimedCueOptions,
): SubtitleCue[] {
  const maxWords = options?.maxWordsPerCue ?? MAX_WORDS_PER_TIMED_CUE;
  const minDuration = options?.minCueDurationSecs ?? MIN_CUE_DURATION_SECS;
  const maxChars = options?.maxCharsPerLine ?? MAX_CHARS_PER_LINE;

  const cues: SubtitleCue[] = [];
  let buffer: WordTiming[] = [];

  const flush = (): void => {
    if (buffer.length === 0) return;
    cues.push({
      startSeconds: buffer[0].startSeconds,
      endSeconds: buffer[buffer.length - 1].endSeconds,
      text: buffer.map(entry => entry.word).join(' '),
    });
    buffer = [];
  };

  const breakAfter = balancedBreaks(words, maxWords);

  const pauseBroken = new Set<number>();
  for (const [i, word] of words.entries()) {
    const prev = buffer[buffer.length - 1];
    if (prev && word.startSeconds - prev.endSeconds >= PAUSE_BREAK_SECS) {
      flush();
      pauseBroken.add(cues.length - 1);
    }
    buffer.push(word);
    const textLength = buffer.reduce((sum, entry) => sum + entry.word.length + 1, -1);

    if (SENTENCE_END_PATTERN.test(word.word)) { flush(); continue; }
    if (breakAfter.has(i) || buffer.length >= maxWords) { flush(); continue; }
    if (textLength >= maxChars * 2 - 6) { flush(); continue; }
    if (CLAUSE_END_PATTERN.test(word.word) && buffer.length >= 5) { flush(); continue; }
  }
  flush();

  for (let i = 0; i < cues.length; i++) {
    const cue = cues[i];
    // Cut at a held pause: keep the lead-in up until the held word lands.
    if (pauseBroken.has(i) && i + 1 < cues.length) {
      const next = cues[i + 1].startSeconds;
      if (next - cue.endSeconds <= PAUSE_HOLD_MAX_SECS) cue.endSeconds = Math.max(cue.endSeconds, next);
    }
    const desiredEnd = cue.startSeconds + minDuration;
    if (cue.endSeconds < desiredEnd) {
      const cap = i + 1 < cues.length ? cues[i + 1].startSeconds : desiredEnd;
      cue.endSeconds = Math.max(cue.endSeconds, Math.min(desiredEnd, cap));
    }
    cue.text = wrapSubtitleText(cue.text, maxChars);
  }

  return cues;
}
