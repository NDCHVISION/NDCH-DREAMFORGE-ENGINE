import { Gfx, PENCIL, rng, type Ctx, type Env, type P } from "./core";
import type { Film } from "./film";
import { darken, daisy, dogRose, glowBand, gouache, grass, leaf, lighten, pencil, sheet, stroke, sunflower, type Line } from "./folkTaleKit";

// REALMS 001 · ABUNDANCE — look-test stills in the folk-tale storybook medium: gouache and watercolour over an HB pencil
// drawing on cream cartridge. One greenhouse workshop at three moments of the song:
//   0  dawn (intro, about 0:05, "Light on the glass..."): rain on blue-grey glass, the first warm light at the top right
//   1  chorus 1 ("This is abundance, an open room,"): the glass turns gold, the roof vents open, plants grown taller
//   2  final chorus (3:42 on, key change): everything in bloom, the glass door swung outward onto the morning field
// The caption band (x 380–1540, y 800–960) sits on the dark shelf under the bench, clear of faces and the key action.
// Captions and the NDCH flat mark are composited afterwards by the shared NDCH overlay (same caption law as Remotion).

const W = 1920, H = 1080;
const ov = (cx: number, cy: number, rx: number, ry: number, n = 28, rot = 0): P[] =>
  Array.from({ length: n }, (_, i) => { const a = (i / n) * Math.PI * 2, x = Math.cos(a) * rx, y = Math.sin(a) * ry; return [cx + x * Math.cos(rot) - y * Math.sin(rot), cy + x * Math.sin(rot) + y * Math.cos(rot)] as P; });
const box = (x: number, y: number, w: number, h: number): P[] => [[x, y], [x + w, y], [x + w, y + h], [x, y + h]];
const SKIN = "#7e4e33", SKIN_L = "#9a6443", HAIR = "#241a15";

// paint a shape: opaque gouache with dry-brush drag and a settled rim, then the pencil over it
const paint = (c: Ctx, pts: P[], col: string, seed: number, o: { a?: number; drag?: number; line?: number; rim?: boolean } = {}) => {
  gouache(c, pts, col, { seed, a: o.a ?? 1, wob: 2.5, tex: o.drag === 0 ? undefined : { cols: [lighten(col, 0.18), darken(col, 0.12)], n: o.drag ?? 40, len: 60, w: 2.2, ang: -0.35, a: 0.3 }, rim: o.rim === false ? undefined : darken(col, 0.25), rimW: 1.4, rimA: 0.35 });
  if (o.line !== 0) pencil(c, { pts, seed: seed + 900, closed: true, a: o.line ?? 0.55, w: 1.1 });
};
const pen = (c: Ctx, pts: P[], seed: number, a = 0.6, w = 1.1) => pencil(c, { pts, seed, a, w } as Line);
const wash = (c: Ctx, pts: P[], col: string, a: number) => { c.globalAlpha = a; c.fillStyle = col; c.beginPath(); pts.forEach(([x, y], i) => (i ? c.lineTo(x, y) : c.moveTo(x, y))); c.closePath(); c.fill(); c.globalAlpha = 1; };
const hand = (c: Ctx, text: string, x: number, y: number, size: number, rot = 0, col = "#3b2f25") => { c.save(); c.translate(x, y); c.rotate(rot); c.font = `italic ${size}px Caladea, "DejaVu Serif", serif`; c.fillStyle = col; c.globalAlpha = 0.85; c.fillText(text, 0, 0); c.restore(); c.globalAlpha = 1; };

// ------------------------------------------------------------------ shared set pieces
// the glass wall: panes between painted iron glazing bars
const glass = (c: Ctx, pane: (r: number, k: number) => string, bar: string, seed: number) => {
  const cols = 8, rows = 3, top = 170, bot = 670, pw = W / cols, ph = (bot - top) / rows;
  for (let r = 0; r < rows; r++) for (let k = 0; k < cols; k++) gouache(c, box(k * pw + 7, top + r * ph + 7, pw - 14, ph - 14), pane(r, k), { seed: seed + r * 10 + k, wob: 2, tex: { cols: ["#ffffff"], n: 14, len: 90, w: 3, ang: 1.2, a: 0.12 } });
  for (let k = 0; k <= cols; k++) { const x = k * pw; paint(c, box(x - 8, top - 10, 16, bot - top + 20), bar, seed + 100 + k, { drag: 6, line: 0.45 }); }
  for (let r = 0; r <= rows; r++) { const y = top + r * ph; paint(c, box(-10, y - 7, W + 20, 14), bar, seed + 200 + r, { drag: 10, line: 0.4 }); }
};
const roof = (c: Ctx, col: string, seed: number) => { paint(c, [[-20, -20], [W + 20, -20], [W + 20, 175], [-20, 150]], col, seed, { drag: 30, line: 0.3 }); for (let i = 0; i < 12; i++) pen(c, [[i * 180 - 40, -10], [i * 180 + 30, 165]], seed + i, 0.35); };
// the bench top, its apron, and the shelf in shadow below (crates, stacked pots): the caption sits over this dark band
const bench = (c: Ctx, seed: number, top = "#b9773f") => {
  paint(c, box(-10, 690, W + 20, 400), "#4a3022", seed, { drag: 120, line: 0 });
  [[90, 1.0], [560, 0.8], [1180, 0.9], [1610, 1.0]].forEach(([x, s], i) => { paint(c, box(x, 905, 230 * s, 160), "#6a4630", seed + 10 + i, { drag: 30, line: 0.4 }); for (let k = 1; k < 4; k++) pen(c, [[x + 4, 905 + k * 40], [x + 230 * s - 4, 905 + k * 40]], seed + 20 + i * 4 + k, 0.3); });
  [[420, 935], [470, 920], [1010, 945], [1520, 930]].forEach(([x, y], i) => paint(c, [[x - 40, y], [x + 40, y], [x + 30, y + 70], [x - 30, y + 70]], "#8a4f33", seed + 40 + i, { drag: 8 }));
  paint(c, box(-10, 690, W + 20, 120), top, seed + 1, { drag: 160, line: 0.35 });
  for (let i = 0; i < 7; i++) pen(c, [[-10, 712 + i * 15], [W + 10, 708 + i * 15 + ((i * 7) % 5)]], seed + 50 + i, 0.18, 0.8);
  paint(c, box(-10, 800, W + 20, 26), darken(top, 0.3), seed + 2, { drag: 30, line: 0.4 });
};
const envelope = (c: Ctx, x: number, y: number, s: number, rot: number, name: string, seed: number) => {
  c.save(); c.translate(x, y); c.rotate(rot);
  paint(c, box(-70 * s, -46 * s, 140 * s, 92 * s), "#efe3c6", seed, { drag: 6 });
  pen(c, [[-70 * s, -46 * s], [0, -6 * s], [70 * s, -46 * s]], seed + 1, 0.5);
  hand(c, name, -54 * s, 28 * s, 26 * s);
  c.restore();
};
const seedling = (c: Ctx, x: number, y: number, h: number, seed: number) => {
  stroke(c, [[x, y], [x - 2, y - h * 0.5], [x + 2, y - h]], 4, 2.5, "#4d6b2c");
  leaf(c, { x: x + 1, y: y - h, a: -0.6, len: 34, wid: 18, col: "#6f9a3a", seed });
  leaf(c, { x: x - 1, y: y - h + 4, a: Math.PI + 0.6, len: 30, wid: 16, col: "#5f8a32", seed: seed + 1 });
  paint(c, [[x - 30, y - 6], [x + 30, y - 6], [x + 22, y + 36], [x - 22, y + 36]], "#b5653b", seed + 2, { drag: 8 });
};
// a climbing stem with alternate leaves and an optional bloom
const climber = (c: Ctx, x: number, y: number, h: number, seed: number, bloom?: (x: number, y: number) => void, col = "#5f8a32") => {
  const r = rng(seed), pts: P[] = []; for (let k = 0; k <= 8; k++) pts.push([x + Math.sin(k * 0.8 + r() * 2) * 14, y - (k / 8) * h]);
  stroke(c, pts, 7, 3, "#3f5f25");
  for (let k = 1; k < 8; k++) { const [px, py] = pts[k], side = k % 2 ? 1 : -1; leaf(c, { x: px, y: py, a: side > 0 ? -0.5 : Math.PI + 0.5, len: 62 - k * 3, wid: 30 - k, col: k % 3 ? col : darken(col, 0.15), seed: seed + k, serr: 0.08 }); }
  if (bloom) bloom(pts[8][0], pts[8][1]);
};
const vine = (c: Ctx, pts: P[], seed: number, flowers = false) => {
  stroke(c, pts, 5, 3, "#3f5f25");
  pts.slice(1).forEach(([x, y], i) => { leaf(c, { x, y, a: 1.1 + (i % 2) * 0.9, len: 44, wid: 24, col: i % 2 ? "#6f9a3a" : "#577f2e", seed: seed + i, cord: 0.2 }); if (flowers && i % 2 === 0) dogRose(c, x - 14, y + 34, 18, i, 0.85, seed + 50 + i); });
};
const bellBrass = (c: Ctx, x: number, y: number, ring: boolean, seed: number) => {
  paint(c, box(x - 40, y - 82, 80, 14), "#8d6b2a", seed, { drag: 4 });
  pen(c, [[x, y - 68], [x, y - 30]], seed + 1, 0.7, 1.6);
  c.save(); c.translate(x, y - 30); c.rotate(ring ? 0.28 : 0);
  paint(c, [[-12, 0], [12, 0], [30, 46], [44, 66], [-44, 66], [-30, 46]], "#c49a3e", seed + 2, { drag: 12 });
  wash(c, [[-6, 6], [4, 6], [-14, 58], [-30, 58]], "#f3dc93", 0.6);
  c.restore();
  if (ring) for (let i = 0; i < 3; i++) { const R = 70 + i * 18; pen(c, Array.from({ length: 6 }, (_, k) => [x + Math.cos(-0.9 + k * 0.1) * R, y + 10 + Math.sin(-0.9 + k * 0.1) * R] as P), seed + 10 + i, 0.5); pen(c, Array.from({ length: 6 }, (_, k) => [x - Math.cos(-0.9 + k * 0.1) * R, y + 10 + Math.sin(-0.9 + k * 0.1) * R] as P), seed + 20 + i, 0.5); }
};
// the singer: a brown-skinned woman, painted simply; (x, y) = the base of her neck; arms "work" or "open"
const singer = (c: Ctx, x: number, y: number, s: number, dress: string, arms: "work" | "open", seed: number) => {
  const S = (p: P[]): P[] => p.map(([a, b]) => [x + a * s, y + b * s]);
  if (arms === "open") { stroke(c, S([[-40, 30], [-110, -20], [-160, -90]]), 30 * s, 22 * s, dress); stroke(c, S([[40, 30], [110, -20], [160, -90]]), 30 * s, 22 * s, dress); paint(c, ov(x - 168 * s, y - 104 * s, 20 * s, 16 * s), SKIN, seed + 1, { drag: 4 }); paint(c, ov(x + 168 * s, y - 104 * s, 20 * s, 16 * s), SKIN, seed + 2, { drag: 4 }); }
  paint(c, S([[-50, 10], [50, 10], [70, 120], [95, 300], [-95, 300], [-70, 120]]), dress, seed + 3, { drag: 60 });
  paint(c, S([[-16, -30], [16, -30], [18, 14], [-18, 14]]), SKIN, seed + 4, { drag: 6 });
  paint(c, ov(x, y - 78 * s, 48 * s, 58 * s, 28), SKIN, seed + 5, { drag: 14 });
  wash(c, ov(x - 16 * s, y - 92 * s, 22 * s, 30 * s, 20), SKIN_L, 0.55);
  // the hair: a cap that follows the skull, with a soft hairline, and a puff on top
  const cap: P[] = [];
  for (let i = 0; i <= 16; i++) { const a = Math.PI + (i / 16) * Math.PI; cap.push([x + Math.cos(a) * 54 * s, y - 80 * s + Math.sin(a) * 66 * s]); }
  for (let i = 16; i >= 0; i--) { const a = Math.PI + (i / 16) * Math.PI; cap.push([x + Math.cos(a) * 46 * s, y - 100 * s + Math.sin(a) * 26 * s]); }
  paint(c, cap, HAIR, seed + 6, { drag: 10, line: 0.3 });
  paint(c, ov(x, y - 160 * s, 38 * s, 28 * s, 20), HAIR, seed + 7, { drag: 10, line: 0.3 });
  const F = "#2a1a12";   // the face: closed-eye smile, in dark umber so it reads on brown skin
  stroke(c, [[x - 26 * s, y - 74 * s], [x - 17 * s, y - 82 * s], [x - 8 * s, y - 74 * s]], 3.4 * s, 3 * s, F);
  stroke(c, [[x + 8 * s, y - 74 * s], [x + 17 * s, y - 82 * s], [x + 26 * s, y - 74 * s]], 3.4 * s, 3 * s, F);
  stroke(c, [[x - 15 * s, y - 50 * s], [x, y - 40 * s], [x + 15 * s, y - 50 * s]], 3.4 * s, 3 * s, F);
  wash(c, ov(x - 30 * s, y - 60 * s, 10 * s, 6 * s), "#c4603f", 0.35); wash(c, ov(x + 30 * s, y - 60 * s, 10 * s, 6 * s), "#c4603f", 0.35);
};

// ------------------------------------------------------------------ 0 · DAWN
const drawDawn = (c: Ctx) => {
  roof(c, "#5d6f80", 1);
  glass(c, (r, k) => (k >= 6 && r === 0 ? "#efcb84" : k >= 5 && r <= 1 ? "#c4b391" : "#8399ad"), "#3e4c54", 10);
  const r = rng(5); c.strokeStyle = "rgba(235,242,250,0.55)"; c.lineCap = "round";   // rain on the glass
  for (let i = 0; i < 260; i++) { const x = r() * W, y = 180 + r() * 480, l = 10 + r() * 26; c.lineWidth = 1.4 + r() * 1.4; c.beginPath(); c.moveTo(x, y); c.lineTo(x + 2, y + l); c.stroke(); }
  for (let i = 0; i < 140; i++) wash(c, ov(r() * W, 180 + r() * 480, 3 + r() * 3, 3 + r() * 4, 8), "#eef4fa", 0.5);
  wash(c, [[1820, 160], [1920, 160], [1500, 690], [1260, 690]], "#f3d48e", 0.55);   // the first light breaking through
  wash(c, [[1660, 160], [1730, 160], [1220, 690], [1080, 690]], "#f0d79c", 0.38);
  paint(c, box(40, 220, 250, 450), "#55666e", 30, { drag: 30 });   // the door, unlatched and just ajar
  gouache(c, box(64, 244, 202, 190), "#9ab0c4", { seed: 31, wob: 2 }); gouache(c, box(64, 452, 202, 190), "#9ab0c4", { seed: 32, wob: 2 });
  wash(c, ov(250, 460, 10, 10), "#c49a3e", 1);
  bellBrass(c, 360, 300, false, 40);
  bench(c, 60);
  wash(c, ov(1700, 745, 260, 42, 30), "#f0c27c", 0.5);   // the lamp's warm pool, the lamp, a moth
  paint(c, ov(1640, 706, 70, 18), "#2f6a4f", 70); stroke(c, [[1640, 700], [1672, 590], [1700, 470]], 14, 10, "#b9943c");
  paint(c, [[1650, 490], [1690, 410], [1820, 410], [1860, 490]], "#2f6a4f", 71, { drag: 20 });
  wash(c, ov(1755, 494, 70, 12), "#fff0b8", 0.95);
  wash(c, ov(1570, 450, 12, 7, 10, 0.4), "#efe3cf", 0.9);
  // the ledger open wide, envelopes labelled by hand, a mug, seedlings
  paint(c, [[950, 700], [1180, 684], [1410, 700], [1416, 790], [1180, 778], [944, 790]], "#7a3f2a", 80, { drag: 10 });
  paint(c, [[965, 690], [1176, 678], [1176, 768], [960, 778]], "#f6eedb", 81, { drag: 0 }); paint(c, [[1184, 678], [1395, 690], [1400, 778], [1184, 768]], "#f6eedb", 82, { drag: 0 });
  for (let i = 0; i < 6; i++) { pen(c, [[975, 702 + i * 12], [1170, 694 + i * 12]], 83 + i, 0.25, 0.7); pen(c, [[1192, 694 + i * 12], [1388, 702 + i * 12]], 90 + i, 0.25, 0.7); }
  ["3", "7", "12", "4", "9"].forEach((n, i) => hand(c, n, 1010, 704 + i * 13, 13, 0, "#2e4a7a"));
  envelope(c, 560, 770, 1, -0.12, "okra", 100); envelope(c, 720, 745, 1, 0.08, "basil", 104); envelope(c, 450, 735, 0.9, 0.18, "marigold", 108);
  paint(c, box(1480, 668, 80, 90), "#3f8f8a", 120, { drag: 10 }); paint(c, ov(1572, 700, 18, 22), "#3f8f8a", 121, { drag: 0 });
  for (let i = 0; i < 3; i++) pen(c, [[1500 + i * 20, 655], [1494 + i * 20, 630], [1504 + i * 20, 605]], 122 + i, 0.4);
  [[180, 690], [270, 700], [1800, 700]].forEach(([x, y], i) => seedling(c, x, y, 70 + i * 6, 130 + i * 5));
  stroke(c, [[1480, 800], [1400, 772], [1330, 745]], 54, 46, "#3f6f8f");   // a hand on the ledger (brown skin), pen in hand
  paint(c, ov(1306, 736, 36, 27, 22, -0.5), SKIN, 140, { drag: 6 }); stroke(c, [[1294, 716], [1250, 664]], 6, 4, "#2a2320");
};

// ------------------------------------------------------------------ 1 · CHORUS
const drawChorus = (c: Ctx) => {
  roof(c, "#f0d28e", 200);
  wash(c, ov(1500, 110, 150, 150, 40), "#fff2c0", 0.85);
  glass(c, (r, k) => (r === 0 && k % 2 === 1 ? "#fbe7ab" : r === 0 ? "#f4d283" : "#efc670"), "#596a52", 210);
  for (let k = 1; k < 8; k += 2) paint(c, [[k * 240 + 7, 177], [k * 240 + 233, 177], [k * 240 + 243, 137], [k * 240 - 3, 137]], "#f7dc95", 230 + k, { drag: 8 });   // the vents, open
  wash(c, [[1400, 150], [1500, 150], [1060, 690], [820, 690]], "#fff3c4", 0.5);
  wash(c, [[1540, 150], [1610, 150], [1460, 690], [1300, 690]], "#fff3c4", 0.42);
  gouache(c, box(40, 220, 250, 450), "#fdf1c6", { seed: 240, wob: 2 });   // the door open into the room
  paint(c, [[40, 220], [-60, 250], [-60, 650], [40, 670]], "#6f7f68", 241, { drag: 16 });
  bellBrass(c, 360, 300, true, 250);
  climber(c, 120, 690, 430, 260, (x, y) => sunflower(c, { x, y, r: 34, rot: -0.2, sq: 0.9, seed: 261 }));
  climber(c, 230, 690, 360, 270);
  climber(c, 1830, 690, 420, 280, (x, y) => dogRose(c, x, y, 26, 0.3, 0.9, 281));
  vine(c, [[0, 260], [90, 230], [200, 250], [320, 225], [440, 245], [560, 222]], 290);
  pen(c, [[760, 30], [760, 170]], 300, 0.6);   // the hanging fern
  for (let i = 0; i < 9; i++) { const a = Math.PI / 2 + (i - 4) * 0.27; leaf(c, { x: 760, y: 200, a, len: 120, wid: 26, col: i % 2 ? "#6f9a3a" : "#577f2e", seed: 301 + i, serr: 0.15 }); }
  paint(c, ov(760, 190, 50, 34), "#b5653b", 315, { drag: 10 });
  ([[1120, 168, "#4c6fb5"], [1210, 172, "#3f9f9a"]] as [number, number, string][]).forEach(([x, y, col], i) => { paint(c, ov(x, y, 26, 16), col, 320 + i, { drag: 4 }); wash(c, ov(x - 14, y - 5, 3, 3), "#1d1712", 1); });
  paint(c, ov(545, 470, 16, 20, 14, -0.3), "#8c7ad8", 330, { drag: 0 }); paint(c, ov(575, 470, 16, 20, 14, 0.3), "#8c7ad8", 331, { drag: 0 });
  bench(c, 340);
  for (let i = 0; i < 6; i++) { const x = 470 + i * 150; paint(c, [[x - 36, 676], [x + 36, 676], [x + 28, 726], [x - 28, 726]], ["#4c6fb5", "#b5653b", "#3f8f8a"][i % 3], 360 + i, { drag: 8 }); for (let k = 0; k < 5; k++) leaf(c, { x, y: 676, a: -Math.PI / 2 + (k - 2) * 0.45, len: 70, wid: 26, col: k % 2 ? "#6f9a3a" : "#577f2e", seed: 370 + i * 5 + k }); }
  paint(c, box(1090, 656, 170, 44), "#7a3f2a", 400, { drag: 6 }); envelope(c, 1150, 630, 0.7, -0.1, "basil", 401);
  singer(c, 1560, 540, 0.95, "#3f8f8a", "work", 420);   // the singer at work, watering can in hand
  paint(c, [[1330, 560], [1440, 560], [1430, 660], [1340, 660]], "#8aa2a8", 440, { drag: 10 }); stroke(c, [[1340, 590], [1250, 520]], 16, 10, "#8aa2a8");
  for (let i = 0; i < 6; i++) wash(c, ov(1236 - i * 14, 530 + i * 18, 4, 5), "#d7ecf6", 0.9);
  stroke(c, [[1530, 600], [1470, 600], [1440, 596]], 34, 30, "#3f8f8a"); paint(c, ov(1440, 598, 22, 18), SKIN, 441, { drag: 0 });
};

// ------------------------------------------------------------------ 2 · BLOOM
const drawBloom = (c: Ctx) => {
  roof(c, "#f8e2a6", 500);
  glass(c, (r) => (r === 0 ? "#fff0c2" : "#fbe3a3"), "#6a7a5a", 510);
  const dx = 760, dy = 200, dw = 400, dh = 490;   // the doorway and the morning beyond
  paint(c, box(dx - 24, dy - 24, dw + 48, dh + 40), "#6a7a5a", 540, { drag: 12 });
  c.save(); c.beginPath(); c.rect(dx, dy, dw, dh); c.clip();
  glowBand(c, [dx, dy, dx + dw, dy + dh], "#cfe4ef", [[0, 1], [1, 1]]);
  glowBand(c, [dx, dy, dx + dw, dy + dh], "#fff3c4", [[0, 0], [0.55, 0.8], [1, 0.3]]);
  wash(c, ov(dx + 290, dy + 130, 110, 110, 30), "#fbe28a", 0.4); wash(c, ov(dx + 290, dy + 130, 70, 70, 30), "#f8d24e", 1);
  paint(c, [[dx - 20, dy + 330], [dx + 140, dy + 300], [dx + 300, dy + 320], [dx + dw + 20, dy + 290], [dx + dw + 20, dy + dh + 20], [dx - 20, dy + dh + 20]], "#9cc66f", 541, { drag: 40, line: 0.3 });
  paint(c, [[dx - 20, dy + 400], [dx + 200, dy + 370], [dx + dw + 20, dy + 395], [dx + dw + 20, dy + dh + 20], [dx - 20, dy + dh + 20]], "#6fa64e", 542, { drag: 40, line: 0.3 });
  grass(c, { x0: dx, x1: dx + dw, base: () => dy + dh, n: 260, h: [20, 60], w: 2, cols: ["#4f7f33", "#6f9a3a", "#8cb256"], seed: 543 });
  for (let i = 0; i < 9; i++) daisy(c, dx + 30 + i * 44, dy + 440 + (i % 2) * 22, 12, 550 + i);
  [[dx + 80, dy + 90], [dx + 130, dy + 116]].forEach(([x, y], i) => pen(c, [[x - 14, y + 4], [x, y - 4], [x + 14, y + 4]], 560 + i, 0.8, 1.6));
  c.restore();
  paint(c, [[dx + dw, dy], [dx + dw + 150, dy + 40], [dx + dw + 150, dy + dh - 30], [dx + dw, dy + dh]], "#8fa08a", 570, { drag: 20 });   // the door leaf, swung outward
  wash(c, [[dx + dw + 20, dy + 40], [dx + dw + 130, dy + 70], [dx + dw + 130, dy + 200], [dx + dw + 20, dy + 170]], "#fff7dc", 0.5);
  bellBrass(c, dx - 80, 300, true, 580);
  climber(c, 110, 690, 470, 600, (x, y) => sunflower(c, { x, y, r: 50, rot: -0.2, sq: 0.9, seed: 601 }));   // everything in bloom
  climber(c, 260, 690, 380, 610, (x, y) => dogRose(c, x, y, 30, 0.4, 0.9, 611));
  climber(c, 420, 690, 300, 620, (x, y) => daisy(c, x, y, 26, 621, 0, 0.9));
  climber(c, 1500, 690, 330, 630, (x, y) => daisy(c, x, y, 26, 631, 0, 0.9));
  climber(c, 1830, 690, 460, 640, (x, y) => sunflower(c, { x, y, r: 50, rot: 0.2, sq: 0.9, seed: 641 }));
  vine(c, [[0, 230], [110, 210], [230, 232], [350, 205], [470, 228], [600, 204], [700, 224]], 650, true);
  vine(c, [[1220, 226], [1340, 205], [1460, 230], [1580, 206], [1700, 228], [1820, 208], [1930, 226]], 670, true);
  const r = rng(690); for (let i = 0; i < 18; i++) wash(c, ov(r() * W, r() * 680, 9, 5, 10, r() * 3), ["#f3a3bf", "#ffffff", "#f6cf55"][i % 3], 0.9);
  paint(c, ov(605, 420, 16, 20, 14, -0.3), "#8c7ad8", 700, { drag: 0 }); paint(c, ov(635, 420, 16, 20, 14, 0.3), "#8c7ad8", 701, { drag: 0 });
  paint(c, ov(1315, 380, 14, 18, 14, -0.3), "#f3a3bf", 702, { drag: 0 }); paint(c, ov(1343, 380, 14, 18, 14, 0.3), "#f3a3bf", 703, { drag: 0 });
  bench(c, 710);
  for (let i = 0; i < 4; i++) { const x = 200 + i * 140; paint(c, [[x - 36, 676], [x + 36, 676], [x + 28, 726], [x - 28, 726]], ["#3f8f8a", "#b5653b"][i % 2], 730 + i, { drag: 8 }); for (let k = 0; k < 4; k++) leaf(c, { x, y: 676, a: -Math.PI / 2 + (k - 1.5) * 0.5, len: 60, wid: 24, col: "#6f9a3a", seed: 740 + i * 4 + k }); dogRose(c, x, 612, 20, i, 0.9, 760 + i); }
  paint(c, [[1300, 650], [1480, 650], [1460, 710], [1320, 710]], "#b9773f", 770, { drag: 20 });
  ([[1340, 640, "#d8503c"], [1390, 632, "#e6a23a"], [1440, 642, "#d8503c"], [1365, 615, "#6f9a3a"]] as [number, number, string][]).forEach(([x, y, col], i) => paint(c, ov(x, y, 28, 24), col, 780 + i, { drag: 6 }));
  envelope(c, 1650, 720, 0.75, 0.1, "save", 790); envelope(c, 1760, 735, 0.75, -0.08, "share", 794);
  singer(c, 960, 540, 0.85, "#d9a441", "open", 800);   // the singer in the open doorway, arms wide to the morning
};

const SHOTS = [drawDawn, drawChorus, drawBloom];
const draw = (i: number) => (ctx: Ctx, _frame: number, env: Env) => {
  const g = new Gfx(ctx, env, 0, PENCIL);
  sheet(g, [[1500, 200, 900, i === 0 ? "#e9e2cf" : "#fbefc8"]]);
  ctx.setTransform(env.scale, 0, 0, env.scale, 0, 0);
  SHOTS[i](g.cur);
  g.paper("paper", 0.12); g.paper("coldpress", 0.08);
};
export const abundance: Film = {
  meta: { title: "REALMS 001 Abundance look test · folk-tale storybook", W, H, fps: 30, bpm: 60, durationFrames: 90 },
  assets: { images: {} },
  shots: [0, 1, 2].map((i) => ({ id: ["dawn", "chorus", "bloom"][i], start: i * 30, end: (i + 1) * 30, draw: draw(i) })),
};
