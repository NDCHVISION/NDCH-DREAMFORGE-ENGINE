/**
 * FREQ release gate: every check a release must pass before it is posted, run on the actual files
 * that will be uploaded. `fail` blocks the release; `warn` needs a human decision; `ok` passes.
 */
import { execFileSync } from 'node:child_process';
import { readFileSync, statSync } from 'node:fs';
import jpeg from 'jpeg-js';
import { FREQ_TOLERANCE_HZ, KEY_MIN_MARGIN, lockBase, resolveBinaural } from './binaural.ts';
import { dftMag, loudness, peakHz, readStereo } from './audio/binaural-mix.ts';
import { detectKey, nearestScaleNote } from './audio/key.ts';
import { validatePost, type ReelPost } from './post-kit.ts';

export type Level = 'ok' | 'warn' | 'fail';
export interface Check { area: string; name: string; level: Level; detail: string }

/** Platform numbers the gate holds releases to. */
export const QC = {
  loudnessLufs: -14, loudnessTolLu: 1, maxTruePeakDbtp: -1,
  shortMaxS: 180, // YouTube Shorts cap; Reels past 3:00 aren't recommended to non-followers
  minAudioKbps: 256,
  youtubeThumbMaxBytes: 2 * 1024 * 1024, youtubeThumbMinW: 1280,
  verticalCoverMinW: 1080,
  coverLookFrom: 5, coverLookMin: 0.9, coverLineMin: 0.8, // (the number changes and the sky behind the emblem differs: the same design scores 0.86 up)
  // from FREQ 005 on, every cover must match the approved look (FREQ_COVERS.md)
  // Vertical text safe area (1080×1920): clear of the top bar and of the caption/username block and
  // side buttons that Reels and TikTok draw over the bottom and right of the frame.
  safe: { top: 160, bottom: 1600, left: 60, right: 960 },
};

const c = (area: string, name: string, level: Level, detail: string): Check => ({ area, name, level, detail });

interface Stream { codec_type: string; codec_name: string; width?: number; height?: number; pix_fmt?: string; sample_rate?: string; channels?: number; bit_rate?: string; r_frame_rate?: string }
function probe(path: string): { streams: Stream[]; duration: number } {
  const j = JSON.parse(execFileSync('ffprobe', ['-v', 'error', '-show_streams', '-show_format', '-of', 'json', path], { encoding: 'utf8' }));
  return { streams: j.streams, duration: Number(j.format.duration) };
}

/**
 * The base the whole track was really mixed at, from its binaural report: the locked note, or the protocol base when the
 * mixer kept it because the key was unclear. Every cut is a trim of that mix, so its tones must match this base.
 */
export function mixBaseHz(report: { key?: { locked_to?: string; protocol_base_hz?: number; kept_protocol_base_reason?: string } }): number | undefined {
  const locked = Number(/\(([\d.]+) Hz\)/.exec(report.key?.locked_to ?? '')?.[1]);
  return locked || (report.key?.kept_protocol_base_reason ? report.key.protocol_base_hz : undefined) || undefined;
}

/**
 * The tone pair one file must carry, and why. A cut is a trim of the mix, and a few bars can sound clearly in another key
 * than the whole track (FREQ 006), so when the mix's own report is there a cut is held to the base it was mixed at.
 */
export function expectedTones(spec: ReturnType<typeof resolveBinaural>, role: 'full' | 'short', mixedBaseHz: number | undefined, key: () => ReturnType<typeof detectKey>): { spec: ReturnType<typeof resolveBinaural>; how: string } {
  if (!spec.key_lock) return { spec, how: 'protocol base' };
  const mix = () => ({ spec: lockBase(spec, mixedBaseHz!), how: `base of the full mix, ${mixedBaseHz} Hz` });
  if (role === 'short' && mixedBaseHz) return mix();
  const k = key();
  if (k.margin >= KEY_MIN_MARGIN) return { spec: lockBase(spec, nearestScaleNote(spec.base_hz, k).hz), how: `locked to ${k.name}` };
  return mixedBaseHz ? mix() : { spec, how: 'protocol base' };
}

/** Technical, loudness, stereo and binaural checks on one finished video. */
export function checkVideo(path: string, role: 'full' | 'short', post: ReelPost, mixedBaseHz?: number): Check[] {
  const area = `${role} video`;
  const out: Check[] = [];
  const p = probe(path);
  const v = p.streams.find((s) => s.codec_type === 'video');
  const a = p.streams.find((s) => s.codec_type === 'audio');
  out.push(v?.codec_name === 'h264' && v.pix_fmt === 'yuv420p' ? c(area, 'video codec', 'ok', `h264 ${v.width}×${v.height}`) : c(area, 'video codec', 'fail', `${v?.codec_name} ${v?.pix_fmt}: upload needs h264 yuv420p`));
  // Deliver 24 or 30 fps only (no 23.976, 46 or other odd rates); beats are timed in seconds, not frames per beat.
  const [num, den] = String(v?.r_frame_rate ?? '0/1').split('/').map(Number);
  const fps = den ? num / den : 0;
  out.push(fps === 24 || fps === 30 ? c(area, 'frame rate', 'ok', `${fps} fps`) : c(area, 'frame rate', 'fail', `${fps.toFixed(3)} fps: deliver 24 or 30 fps only`));
  if (role === 'short') out.push(p.duration <= QC.shortMaxS ? c(area, 'length', 'ok', `${p.duration.toFixed(1)} s`) : c(area, 'length', 'fail', `${p.duration.toFixed(1)} s is over 3:00 (Shorts cap; Reels lose non-follower reach)`));
  else out.push(c(area, 'length', 'ok', `${p.duration.toFixed(1)} s`));
  if (!a) return [...out, c(area, 'audio', 'fail', 'no audio stream')];
  const kbps = Number(a.bit_rate) / 1000;
  out.push(a.codec_name === 'aac' && a.channels === 2 && a.sample_rate === '48000' && kbps >= QC.minAudioKbps
    ? c(area, 'audio format', 'ok', `AAC stereo 48 kHz ${kbps.toFixed(0)} kbps`)
    : c(area, 'audio format', 'fail', `${a.codec_name} ${a.channels}ch ${a.sample_rate} Hz ${kbps.toFixed(0)} kbps: need AAC stereo 48 kHz ≥${QC.minAudioKbps} kbps`));

  const l = loudness(path);
  out.push(Math.abs(l.lufs - QC.loudnessLufs) <= QC.loudnessTolLu ? c(area, 'loudness', 'ok', `${l.lufs.toFixed(1)} LUFS`) : c(area, 'loudness', 'fail', `${l.lufs.toFixed(1)} LUFS: target ${QC.loudnessLufs} ±${QC.loudnessTolLu}`));
  out.push(l.tp <= QC.maxTruePeakDbtp ? c(area, 'true peak', 'ok', `${l.tp.toFixed(1)} dBTP`) : c(area, 'true peak', 'fail', `${l.tp.toFixed(1)} dBTP: keep ≤ ${QC.maxTruePeakDbtp} so platform encoding doesn't clip`));

  const mid = Math.max(0, p.duration / 2 - 15);
  const [L, R] = readStereo(path, mid, Math.min(30, p.duration));
  let same = 0;
  for (let i = 0; i < L.length; i++) same += (L[i] - R[i]) ** 2;
  out.push(same > 1e-6 ? c(area, 'true stereo', 'ok', 'left and right differ') : c(area, 'true stereo', 'fail', 'left = right: the audio was folded to mono, binaural beats are gone'));

  if (post.binaural) {
    const { spec, how } = expectedTones(resolveBinaural(post.binaural), role, mixedBaseHz, () => detectKey(path));
    const fl = peakHz(L, spec.left_hz, 0.3), fr = peakHz(R, spec.right_hz, 0.3);
    const good = Math.abs(fl - spec.left_hz) <= FREQ_TOLERANCE_HZ && Math.abs(fr - spec.right_hz) <= FREQ_TOLERANCE_HZ;
    out.push(c(area, 'binaural tones', good ? 'ok' : 'fail', `L ${fl.toFixed(3)} / R ${fr.toFixed(3)} Hz (expected ${spec.left_hz} / ${spec.right_hz}, ${how}); beat ${(fr - fl).toFixed(3)} Hz`));
    // Each ear's tone should be stronger in its own channel than in the other (music shares the band, so this is a sanity check).
    const own = dftMag(R, spec.right_hz) / dftMag(L, spec.right_hz);
    out.push(own > 3 ? c(area, 'binaural ears', 'ok', `right tone ${(20 * Math.log10(own)).toFixed(0)} dB stronger in the right ear`) : c(area, 'binaural ears', 'fail', 'right-ear tone is not concentrated in the right channel'));
  }
  return out;
}

/** Caption text words, without ASS override tags and line breaks. */
/** Header and end-title styles carry titling, not lyrics. */
export const NON_LYRIC_STYLES = new Set(['Head', 'End']);
export function captionWords(ass: string): string[] {
  return ass.split('\n').filter((l) => l.startsWith('Dialogue:'))
    .map((l) => l.slice(9).split(','))
    .filter((f) => !NON_LYRIC_STYLES.has(f[3].trim()))
    .map((f) => f.slice(9).join(','))
    .flatMap((t) => words(t.replace(/\{[^}]*\}/g, ' ').replace(/\\N/g, ' ')));
}
export const words = (t: string) => t.toLowerCase().replace(/[’']/g, '').replace(/[^a-z0-9\s]/g, ' ').split(/\s+/).filter(Boolean);

/** Word-level diff (LCS): what the lyrics have that the captions lack, and the reverse. */
export function diffWords(lyrics: string[], caps: string[]): { missing: string[]; extra: string[] } {
  const n = lyrics.length, m = caps.length;
  const dp = Array.from({ length: n + 1 }, () => new Uint32Array(m + 1));
  for (let i = n - 1; i >= 0; i--) for (let j = m - 1; j >= 0; j--) dp[i][j] = lyrics[i] === caps[j] ? dp[i + 1][j + 1] + 1 : Math.max(dp[i + 1][j], dp[i][j + 1]);
  const missing: string[] = [], extra: string[] = [];
  let i = 0, j = 0;
  while (i < n && j < m) {
    if (lyrics[i] === caps[j]) { i++; j++; }
    else if (dp[i + 1][j] >= dp[i][j + 1]) missing.push(`${lyrics[i++]} (lyric word ${i})`);
    else extra.push(caps[j++]);
  }
  while (i < n) missing.push(`${lyrics[i++]} (lyric word ${i})`);
  while (j < m) extra.push(caps[j++]);
  return { missing, extra };
}

export function checkCaptions(assPath: string, lyricsPath: string, label: string): Check[] {
  const area = `${label} captions`;
  const ass = readFileSync(assPath, 'utf8');
  const { missing, extra } = diffWords(words(readFileSync(lyricsPath, 'utf8')), captionWords(ass));
  const out = [missing.length || extra.length
    ? c(area, 'match lyric sheet', 'fail', `${missing.length} missing, ${extra.length} extra${missing.length ? `; first missing: ${missing.slice(0, 5).join(', ')}` : ''}${extra.length ? `; first extra: ${extra.slice(0, 5).join(', ')}` : ''}`)
    : c(area, 'match lyric sheet', 'ok', 'every lyric word appears, in order, with nothing extra')];
  out.push(...checkSafeZone(ass, area));
  return out;
}

/** Vertical extent of each positioned caption against the safe area (centre-aligned \pos cues). */
export function checkSafeZone(ass: string, area: string): Check[] {
  const sizes = Object.fromEntries(ass.split('\n').filter((l) => l.startsWith('Style:')).map((l) => { const f = l.slice(6).split(','); return [f[0].trim(), Number(f[2])]; }));
  const bad: string[] = [];
  let worst = 0;
  for (const l of ass.split('\n').filter((x) => x.startsWith('Dialogue:'))) {
    const f = l.slice(9).split(',');
    const text = f.slice(9).join(',');
    const pos = /\\pos\((\d+(?:\.\d+)?),(\d+(?:\.\d+)?)\)/.exec(text);
    if (!pos) continue;
    const size = Number(/\\fs(\d+)/.exec(text)?.[1] ?? sizes[f[3].trim()] ?? 0);
    const lines = text.split('\\N').length;
    const half = (lines * size * 1.2) / 2;
    const top = Number(pos[2]) - half, bottom = Number(pos[2]) + half;
    if (bottom > QC.safe.bottom || top < QC.safe.top) {
      worst = Math.max(worst, bottom - QC.safe.bottom, QC.safe.top - top);
      bad.push(`${f[1]} "${text.replace(/\{[^}]*\}/g, '').replace(/\\N/g, ' / ').slice(0, 40)}"`);
    }
  }
  return [bad.length
    ? c(area, 'safe zone', 'warn', `${bad.length} cue(s) reach into the area Reels/TikTok cover (up to ${Math.round(worst)} px); first: ${bad[0]}`)
    : c(area, 'safe zone', 'ok', `all positioned cues inside y ${QC.safe.top}–${QC.safe.bottom}`)];
}

function imageSize(path: string): { w: number; h: number } {
  const [w, h] = execFileSync('ffprobe', ['-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', path], { encoding: 'utf8' }).trim().split(',').map(Number);
  return { w, h };
}

/** The approved pair every later cover is held to, and the parts that never change, as fractions of the frame (x, y, w, h). */
export const COVER_LOOK = {
  horizontal: { ref: 'assets/covers/templates/freq_look_horizontal.jpg', w: 480, h: 270, parts: { emblem: [0.9, 0.035, 0.085, 0.115], 'word FREQ': [0.03, 0.055, 0.1, 0.085], AFFIRMATIONS: [0.03, 0.77, 0.58, 0.18] } },
  vertical: { ref: 'assets/covers/templates/freq_look_vertical.jpg', w: 270, h: 480, parts: { emblem: [0.43, 0.132, 0.14, 0.066], 'word FREQ': [0.35, 0.2, 0.15, 0.038], AFFIRMATIONS: [0.07, 0.502, 0.86, 0.08] } },
} as const;

/** A JPEG as small gray pixels, each the average of its block. Plain JavaScript, so it also runs in CI, which has no ffmpeg. */
function gray(path: string, w: number, h: number): Float64Array {
  const im = jpeg.decode(readFileSync(path), { useTArray: true, formatAsRGBA: false });
  const out = new Float64Array(w * h);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const x0 = Math.floor((x * im.width) / w), x1 = Math.max(x0 + 1, Math.floor(((x + 1) * im.width) / w));
    const y0 = Math.floor((y * im.height) / h), y1 = Math.max(y0 + 1, Math.floor(((y + 1) * im.height) / h));
    let sum = 0;
    for (let v = y0; v < y1; v++) for (let u = x0; u < x1; u++) {
      const i = (v * im.width + u) * 3;
      sum += 0.299 * im.data[i] + 0.587 * im.data[i + 1] + 0.114 * im.data[i + 2];
    }
    out[y * w + x] = sum / ((x1 - x0) * (y1 - y0));
  }
  return out;
}

/** How closely each fixed part of a cover matches the approved one: 1 is identical, near 0 is a different design. */
export function coverLook(path: string, kind: keyof typeof COVER_LOOK): Record<string, number> {
  const { ref, w, h, parts } = COVER_LOOK[kind];
  const a = gray(path, w, h), b = gray(ref, w, h);
  return Object.fromEntries(Object.entries(parts).map(([name, [fx, fy, fw, fh]]) => {
    // the FREQ line is centered with its number, so it slides a few pixels from one episode to the next
    const at = (dx: number) => {
      let n = 0, sa = 0, sb = 0, saa = 0, sbb = 0, sab = 0;
      for (let y = Math.round(fy * h); y < Math.round((fy + fh) * h); y++) for (let x = Math.round(fx * w); x < Math.round((fx + fw) * w); x++) {
        const p = a[y * w + x + dx], q = b[y * w + x];
        n++; sa += p; sb += q; saa += p * p; sbb += q * q; sab += p * q;
      }
      const d = Math.sqrt((n * saa - sa * sa) * (n * sbb - sb * sb));
      return d ? (n * sab - sa * sb) / d : 0;
    };
    return [name, Math.max(...(name.includes('FREQ') ? [-5, -4, -3, -2, -1, 0, 1, 2, 3, 4, 5] : [0]).map(at))];
  }));
}

export function checkCoverLook(path: string, kind: keyof typeof COVER_LOOK): Check {
  const off = Object.entries(coverLook(path, kind)).filter(([n, s]) => s < (n.includes('FREQ') || n === 'emblem' ? QC.coverLineMin : QC.coverLookMin)).map(([n, s]) => `${n} (${s.toFixed(2)})`);
  return off.length ? c('covers', `${kind} cover look`, 'fail', `off the approved FREQ look: ${off.join(', ')}. See FREQ_COVERS.md`)
    : c('covers', `${kind} cover look`, 'ok', 'emblem, FREQ and AFFIRMATIONS match the approved look');
}

export function checkCovers(post: ReelPost): Check[] {
  const out: Check[] = [];
  const h = post.cover?.horizontal, v = post.cover?.vertical;
  if (!h || !v) out.push(c('covers', 'present', 'fail', 'post needs cover.horizontal and cover.vertical'));
  if (h) {
    const { w, h: ht } = imageSize(h), bytes = statSync(h).size;
    out.push(Math.abs(w / ht - 16 / 9) < 0.02 && w >= QC.youtubeThumbMinW ? c('covers', 'YouTube thumbnail size', 'ok', `${w}×${ht}`) : c('covers', 'YouTube thumbnail size', 'fail', `${w}×${ht}: need 16:9, at least 1280 wide`));
    out.push(bytes < QC.youtubeThumbMaxBytes ? c('covers', 'YouTube thumbnail file', 'ok', `${(bytes / 1048576).toFixed(2)} MB`) : c('covers', 'YouTube thumbnail file', 'fail', `${(bytes / 1048576).toFixed(2)} MB: YouTube rejects thumbnails over 2 MB (export as JPEG)`));
  }
  if (v) {
    const { w, h: ht } = imageSize(v);
    out.push(Math.abs(w / ht - 9 / 16) > 0.02 ? c('covers', 'vertical cover', 'fail', `${w}×${ht}: need 9:16`)
      : w >= QC.verticalCoverMinW ? c('covers', 'vertical cover', 'ok', `${w}×${ht}`) : c('covers', 'vertical cover', 'warn', `${w}×${ht}: below 1080×1920, will look soft on large phones`));
  }
  if (post.series === 'freq' && Number.parseInt(post.posting ?? '', 10) >= QC.coverLookFrom) {
    if (h) out.push(checkCoverLook(h, 'horizontal'));
    if (v) out.push(checkCoverLook(v, 'vertical'));
  }
  return out;
}

export function checkPost(post: ReelPost): Check[] {
  const errs = validatePost(post);
  return [errs.length ? c('post kit', 'copy', 'fail', errs.join('; ')) : c('post kit', 'copy', 'ok', 'all platforms valid (format, hashtags, headphones line, no health claims, location)')];
}

/** What a person still has to do: things a machine can't judge. */
export const MANUAL = [
  'Watch the full cut start to finish once, with sound, without stopping.',
  'Listen on four systems: studio or over-ear headphones, AirPods, a phone speaker, a car. The vocal should stay clear on all four; the hum only matters on headphones.',
  'One-earbud test: the 🎧 pulse disappears with one earbud out.',
  'Look at the cover at thumbnail size (about 200 px wide) next to the last three uploads.',
  'Fresh eyes: someone who did not make it watches the Short and says what it is about in one sentence.',
];

export function renderReport(title: string, checks: Check[]): string {
  const icon = { ok: '✅', warn: '⚠️', fail: '❌' } as const;
  const fails = checks.filter((x) => x.level === 'fail').length, warns = checks.filter((x) => x.level === 'warn').length;
  return [
    `# QC · ${title}`, '',
    fails ? `**NOT READY:** ${fails} failing, ${warns} to review.` : warns ? `**READY after review:** ${warns} item(s) need a decision.` : '**READY.**', '',
    '| | Area | Check | Detail |', '| --- | --- | --- | --- |',
    ...checks.map((x) => `| ${icon[x.level]} | ${x.area} | ${x.name} | ${x.detail.replace(/\|/g, '\\|')} |`), '',
    '## By hand before posting', '', ...MANUAL.map((m) => `- [ ] ${m}`), '',
  ].join('\n');
}
