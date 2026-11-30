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
  // Optional, so a realm can push the whole picture toward its brand colours instead of a stock sunrise.
  skyHigh?: string; // top of the sky at full dawn (default a soft blue)
  light?: string; // the brightest light near the sun and in transitions (default warm white)
  type?: string; // lyric body colour (default bone #F5F2EB)
  hook?: string; // hook words and echo lines (default house gold)
  pulse?: string; // a rare accent for the one payoff hit, e.g. NDCH crimson; falls back to accent
};

// The NDCH brand colours a realm can draw from. See remotion/README.md (Brand palette per realm).
export const BRAND = { black: '#1A1A1A', gold: '#C6A94F', bone: '#F5F2EB', crimson: '#DC143C' } as const;

// How a realm moves and reads, so realms share the engine but not the look. Every field is optional.
export type Look = {
  // Which hits the light answers: every beat, only bar downbeats (default), or only section changes.
  accents?: 'beats' | 'downbeats' | 'sections';
  accentStrength?: number; // 0..1.5, default 1
  drift?: number; // camera breathing inside a section, default 1 (0 = locked off)
  captionWeight?: 400 | 700; // default 700
  captionCase?: 'as-sung' | 'upper'; // default as-sung
  // The 9:16 frame is staged on its own, never cropped from 16:9. Fractions of the frame height/width.
  vertical?: { horizon?: number; sunX?: number; captionBottom?: number; captionPool?: number };
  landscape?: { horizon?: number; sunX?: number; captionBottom?: number; captionPool?: number };
};

export type RealmConfig = {
  series: string; // shown on screen as written, e.g. "NDCH REALMS"
  number: string;
  realm: string;
  title: string;
  bpm?: number;
  hook: string[]; // words shown gold when sung
  seed: number;
  palette: Palette;
  // The Short: starts on the beat at (or before) `start`; runs `bars` bars, or to `end` (seconds) when given.
  short: { start: number; bars: number; end?: number };
  // Small line(s) under the realm name on the title card: the binaural label as in realms/README.md (protocol,
  // both tones, beat). "\n" starts a new line.
  subtitle?: string;
  // The corner watermark: the flat single-colour mark (assets/brand/flat, copied to public/brand/flat).
  // `dark` shows while the sky is dark and cross-fades to `bright` around `brightFrom` (song seconds),
  // before the sky turns gold. The full beveled emblem (logo) stays on the title card only.
  mark?: { dark?: string; bright?: string; brightFrom?: number; fade?: number; opacity?: number } | false;
  // Release audio: gain on the finished mix (song + bed), and the two cuts for Reels, TikTok and Facebook.
  // cut3m (under 3:00) and hook (15 to 25 s, the strongest hook) each run from `start` to `end` (song seconds).
  // `start` is the first sung hook line, so frame one shows it; over the last `fade` seconds the picture fades
  // back into its own first frame (never to black) and the sound fades out, for a clean loop.
  release?: {
    gainDb?: number;
    // A reel's own gainDb is added to the song's, for a window that measures quieter than the whole song.
    cut3m?: { start: number; end: number; fade: number; gainDb?: number };
    hook?: { start: number; end: number; fade: number; gainDb?: number };
    shortFade?: number;
  };
  // The painted world: 'dawn' (default, hills and a sunrise) or 'lighthouse' (a tower on a headland at night), or
  // 'video': a picture plate drawn elsewhere (e.g. the animate cut-paper engine), one for 16:9 and one for 9:16,
  // with its own setups and dissolves. The template then adds only the captions, the flat mark and the title card.
  world?: 'dawn' | 'lighthouse' | 'video';
  // world 'video': the plates, repo-relative in realm.json (realms-prep copies them to public/ and rewrites the paths).
  plates?: { full: string; vertical: string };
  // world 'video': how bright the picture is behind the captions, 0..1 (default 1: the deepest caption pool).
  plateBright?: number;
  // Frames per second: 30 (default) or 24, to match a plate drawn at 24. Delivery is 24 or 30 fps only.
  fps?: 24 | 30;
  // When the hero title card on the full and vertical versions lifts away (song seconds). Default: 9 s before the
  // first sung line, and never under 6 s.
  titleExit?: number;
  // Seconds of quiet open trimmed from the full and vertical versions (the video starts here in the song).
  head?: number;
  // Opacity (0 to 1) of a soft pool of palette.night behind the hero title, for a busy picture plate.
  titleScrim?: number;
  images: { file: string; from?: number; to?: number }[]; // optional plates; none = the painted landscape
  look?: Look;
  // Which brand colours lead this realm (documentation for the palette above; the palette is what renders).
  // The NDCH mark: a small corner mark through the video and above the title on the open.
  // Defaults to brand/ndch-logo.png in public/ (black keyed out); false turns it off.
  logo?: string | false;
  brand?: { hero: keyof typeof BRAND; support: keyof typeof BRAND; guest?: string; note?: string };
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

// full: 16:9, whole song. vertical: 9:16, whole song. short: 9:16, the bar-locked window.
// cut3m and hook are the Reels, TikTok and Facebook cuts: each opens on a sung hook line (frame one shows it),
// with the series tag small in the corner, and ends by fading back into its own first frame.
export type Format = 'full' | 'vertical' | 'short' | 'cut3m' | 'hook';

export type RealmsProps = {
  trackId: string;
  format: Format;
  // Filled by calculateMetadata from public/realms/<trackId>/song.json.
  song?: SongData;
  window?: { start: number; end: number };
};
