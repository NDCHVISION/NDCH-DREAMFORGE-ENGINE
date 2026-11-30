/**
 * Song map: the measured timing of one master (scripts/songmap/songmap.py writes it to <track>/mv/songmap.json).
 * Every video engine reads this instead of estimating: cut on downbeats, change scene at section boundaries,
 * and caption each sung word at its aligned time. Lines whose `source` is "interpolated" were not found in the
 * vocal and must be checked by ear before captions ship.
 */
import { readFileSync } from 'node:fs';

export type SongSection = { start: number; end: number; label: string };
export type SongWord = { text: string; start: number; end: number; interpolated?: boolean };
export type SongLine = {
  section: string; text: string; start: number; end: number; words: SongWord[];
  source: 'aligned' | 'partial' | 'interpolated'; confidence: number; structure?: string;
};
export type SongMap = {
  schema: 1; master: string; master_sha256: string; duration: number; bpm: number;
  beats: number[]; downbeats: number[]; beat_positions: number[]; sections: SongSection[]; lines: SongLine[];
  stats: { aligned: number; partial: number; interpolated: number; lines: number; words_on_voice: number };
};

export const SECTION_LABELS = ['intro', 'verse', 'chorus', 'bridge', 'inst', 'solo', 'break', 'outro'] as const;
/** At least this share of aligned words must sit on vocal energy, or the alignment is not trusted. */
export const MIN_WORDS_ON_VOICE = 0.9;

const ascending = (xs: number[]) => xs.every((x, i) => i === 0 || x > xs[i - 1]);

export function validateSongMap(m: SongMap, where = 'songmap'): string[] {
  const e: string[] = [];
  const at = (s: string) => e.push(`${where}: ${s}`);
  if (m.schema !== 1) at(`schema must be 1, got ${m.schema}`);
  if (!/^[0-9a-f]{64}$/.test(m.master_sha256 ?? '')) at('master_sha256 missing');
  if (!(m.duration > 0)) at('duration must be > 0');
  if (!(m.bpm >= 40 && m.bpm <= 220)) at(`bpm ${m.bpm} out of range`);
  if (!ascending(m.beats) || m.beats.some((b) => b < 0 || b > m.duration)) at('beats must ascend inside the song');
  if (!ascending(m.downbeats)) at('downbeats must ascend');
  const beatSet = new Set(m.beats.map((b) => b.toFixed(2)));
  if (m.downbeats.some((d) => !beatSet.has(d.toFixed(2)))) at('every downbeat must also be a beat');
  if (m.beat_positions.length !== m.beats.length) at('beat_positions must match beats');
  m.sections.forEach((s, i) => {
    if (!(SECTION_LABELS as readonly string[]).includes(s.label)) at(`section ${i} has unknown label "${s.label}"`);
    if (!(s.end > s.start)) at(`section ${i} ends before it starts`);
    if (i && s.start < m.sections[i - 1].end - 0.01) at(`section ${i} overlaps the one before`);
  });
  let prev = -1;
  m.lines.forEach((l, i) => {
    if (!(l.end >= l.start) || l.start < 0 || l.end > m.duration + 0.01) at(`line ${i} "${l.text}" has bad times`);
    if (l.start < prev - 0.05) at(`line ${i} "${l.text}" starts before the line before it`);
    prev = l.start;
    if (!['aligned', 'partial', 'interpolated'].includes(l.source)) at(`line ${i} has unknown source`);
    if (!(l.confidence >= 0 && l.confidence <= 1)) at(`line ${i} confidence out of 0..1`);
    if (!l.words.length) at(`line ${i} has no words`);
    for (const w of l.words) if (w.start < l.start - 0.01 || w.end > l.end + 0.01 || w.end < w.start) at(`line ${i} word "${w.text}" is outside its line`);
    const said = l.text.split(/\s+/).filter(Boolean).length;
    if (l.words.length !== said) at(`line ${i} has ${l.words.length} timed words for ${said} lyric words`);
  });
  if (m.stats.words_on_voice < MIN_WORDS_ON_VOICE) at(`only ${m.stats.words_on_voice} of aligned words sit on the vocal (min ${MIN_WORDS_ON_VOICE})`);
  return e;
}

export function loadSongMap(path: string): SongMap {
  return JSON.parse(readFileSync(path, 'utf8')) as SongMap;
}

/** The measured section playing at time t (seconds), or undefined in silence before or after. */
export function sectionAt(m: SongMap, t: number): SongSection | undefined {
  return m.sections.find((s) => t >= s.start && t < s.end);
}

/** The downbeat nearest to t: put cuts and scene changes here so the picture lands with the music. */
export function nearestDownbeat(m: SongMap, t: number): number {
  return m.downbeats.reduce((best, d) => (Math.abs(d - t) < Math.abs(best - t) ? d : best), m.downbeats[0]);
}

/** Lines that start inside [from, to): the captions of a cut. Times stay song-relative. */
export function linesBetween(m: SongMap, from: number, to: number): SongLine[] {
  return m.lines.filter((l) => l.start >= from && l.start < to);
}

/** Lines that must be checked by ear before captions ship. */
export function unverifiedLines(m: SongMap): SongLine[] {
  return m.lines.filter((l) => l.source !== 'aligned');
}
