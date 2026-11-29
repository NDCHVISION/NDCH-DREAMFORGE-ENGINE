// Data shapes for the REALMS music-video template. song.json is written by scripts/realms-prep.mjs.

export type Word = { w: string; start: number; end: number };
export type Line = { section: number; text: string; start: number; end: number; words: Word[] };
export type Section = { name: string; note: string; instrumental: boolean; start: number; end: number };

export type Palette = {
  night: string; // sky top before dawn
  dusk: string; // sky middle
  horizon: string; // band at the horizon
  sun: string;
  far: string; // far hills
  mid: string;
  near: string;
  ground: string;
  accent: string; // light, steps, rays (gold by default)
};

// How a realm moves and reads, so realms share the engine but not the look. Every field is optional.
export type Look = {
  // Which hits the light answers: every beat, only bar downbeats (default), or only section changes.
  accents?: 'beats' | 'downbeats' | 'sections';
  accentStrength?: number; // 0..1.5, default 1
  drift?: number; // camera breathing inside a section, default 1 (0 = locked off)
  captionWeight?: 400 | 700; // default 700
  captionCase?: 'as-sung' | 'upper'; // default as-sung
  // The 9:16 frame is staged on its own, never cropped from 16:9. Fractions of the frame height/width.
  vertical?: { horizon?: number; sunX?: number; captionBottom?: number };
  landscape?: { horizon?: number; sunX?: number; captionBottom?: number };
};

export type RealmConfig = {
  series: string;
  number: string;
  realm: string;
  title: string;
  bpm?: number;
  hook: string[]; // words shown gold when sung
  seed: number;
  palette: Palette;
  short: { start: number; bars: number }; // the Short: a bar-locked window that loops cleanly
  images: { file: string; from?: number; to?: number }[]; // optional plates; none = the painted landscape
  look?: Look;
};

export type SongData = {
  id: string;
  fps: number;
  duration: number;
  audio: string;
  bpm: number;
  beats: number[];
  downbeats: number[];
  env: { full: number[]; low: number[]; high: number[] };
  sections: Section[];
  lines: Line[];
  realm: RealmConfig;
  shortWindow: { start: number; end: number };
};

export type Format = 'full' | 'short';

export type RealmsProps = {
  trackId: string;
  format: Format;
  // Filled by calculateMetadata from public/realms/<trackId>/song.json.
  song?: SongData;
  window?: { start: number; end: number };
};
