/**
 * flash-check.ts: does a finished film flash often enough to be a seizure risk?
 *
 * The rule is WCAG 2.3.1 (general flash): no more than three flashes in any one second. A flash is a pair of
 * opposite changes in relative luminance of 10% or more, where the darker side is below 0.80, over more than a
 * quarter of a 341 x 256 px area of a 1024 x 768 view. A 9:16 film in that view is 432 x 768, so the area is
 * 79% of its width by a third of its height.
 *
 * It is a screen, not a lab test: it leaves out the separate red-flash rule, which the reviewer still has to look for.
 * Fast objects count too (an eraser going back and forth over white paper, a deck of pages turning), not only strobes.
 */
export const FLASH_MAX_PER_SECOND = 3;
export const FLASH_W = 108;
export const FLASH_H = 192;
const AREA_W = Math.round((FLASH_W * 341) / 432);
const AREA_H = Math.floor(FLASH_H / 3);
const STEP = 4;
const LOOK_BACK = 3;

export interface FlashResult { ok: boolean; worst: number; endFrame: number; windows: { from: number; to: number; worst: number }[] }

/** sRGB bytes (rgb24) to relative luminance, 0 to 1 */
export function luminance(rgb: Uint8Array): Float32Array {
  const lut = new Float32Array(256);
  for (let i = 0; i < 256; i++) { const c = i / 255; lut[i] = c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4; }
  const out = new Float32Array(rgb.length / 3);
  for (let i = 0; i < out.length; i++) out[i] = 0.2126 * lut[rgb[3 * i]] + 0.7152 * lut[rgb[3 * i + 1]] + 0.0722 * lut[rgb[3 * i + 2]];
  return out;
}

/** Share of each area whose pixels are set, sampled every STEP pixels */
function areaShare(mask: Uint8Array, w: number, h: number): Float32Array {
  const sum = new Int32Array((w + 1) * (h + 1));
  for (let y = 0; y < h; y++) for (let x = 0, row = 0; x < w; x++) { row += mask[y * w + x]; sum[(y + 1) * (w + 1) + x + 1] = sum[y * (w + 1) + x + 1] + row; }
  const out: number[] = [];
  for (let y = 0; y + AREA_H <= h; y += STEP) for (let x = 0; x + AREA_W <= w; x += STEP) {
    const a = sum[(y + AREA_H) * (w + 1) + x + AREA_W] - sum[y * (w + 1) + x + AREA_W] - sum[(y + AREA_H) * (w + 1) + x] + sum[y * (w + 1) + x];
    out.push(a / (AREA_W * AREA_H));
  }
  return Float32Array.from(out);
}

/** frames: luminance of each frame at FLASH_W x FLASH_H */
export function flashCheck(frames: Float32Array[], fps: number, w = FLASH_W, h = FLASH_H): FlashResult {
  const n = frames.length;
  if (!n) throw new Error('no frames to check');
  const events: Uint8Array[] = [];
  let dir: Int8Array | undefined;
  for (let f = 0; f < n; f++) {
    const up = new Uint8Array(w * h), down = new Uint8Array(w * h);
    const a = frames[Math.max(0, f - LOOK_BACK)], b = frames[f];
    for (let i = 0; i < w * h; i++) { const d = b[i] - a[i]; if (Math.min(a[i], b[i]) < 0.8) { if (d >= 0.1) up[i] = 1; else if (d <= -0.1) down[i] = 1; } }
    const su = areaShare(up, w, h), sd = areaShare(down, w, h);
    dir ??= new Int8Array(su.length);
    const ev = new Uint8Array(su.length);
    for (let k = 0; k < su.length; k++) {
      const u = su[k] >= 0.25, v = sd[k] >= 0.25;
      if (u === v) continue;
      const s = u ? 1 : -1;
      if (dir[k] !== s) { ev[k] = 1; dir[k] = s; }
    }
    events.push(ev);
  }
  const span = Math.round(fps), run = new Int32Array(events[0].length), per: number[] = [];
  for (let f = 0; f < n; f++) {
    let m = 0;
    for (let k = 0; k < run.length; k++) { run[k] += events[f][k] - (f >= span ? events[f - span][k] : 0); if (run[k] > m) m = run[k]; }
    per.push(m / 2);
  }
  const worst = Math.max(...per), windows: FlashResult['windows'] = [];
  per.forEach((v, f) => {
    if (v <= FLASH_MAX_PER_SECOND) return;
    const last = windows[windows.length - 1];
    if (last && f - last.to <= 2) { last.to = f; last.worst = Math.max(last.worst, v); } else windows.push({ from: f, to: f, worst: v });
  });
  return { ok: worst <= FLASH_MAX_PER_SECOND, worst, endFrame: per.indexOf(worst), windows };
}
