// =====================================================================
//  REALMS 001 ABUNDANCE — one greenhouse workshop, three moments.
//  The caption band (x 380–1540, y 800–960) stays clear of faces and the key action; NDCH captions are added after.
// =====================================================================
const GH = { frame: '#3b4a52', frameL: '#56676f', brass: '#c9a24a', brassD: '#9c7a2e', seed: '#f1e6cc', skin: PAL.skin3, skinL: PAL.skin2, hair: '#231a16' };

// the glass wall: panes on an iron frame, each pane filled by paneFill(x, y, w, h, i)
function glassWall(top, bottom, cols, paneFill, frame = GH.frame) {
  cut(rect(-30, top - 20, W + 60, bottom - top + 40, 0), frame, { key: 'gframe', shadow: false, tear: 0, shade: false });
  const pw = (W + 40) / cols, rows = 3;
  for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
    const x = -20 + c * pw + 9, h = (bottom - top) / rows, y = top + r * h + 9;
    paneFill(x, y, pw - 18, h - 18, r * cols + c, r, c);
  }
}
// a roof of slanted glass above the wall
function roof(y0, y1, c1, c2, key) {
  cut([[-40, -40], [W + 40, -40], [W + 40, y1], [-40, y0]], c1, { key: key + 'r', shadow: false, tear: 0, shade: false, pat: pat.stripes(c2, 10, 160, -0.35) });
}
// seed envelopes with handwritten names
function envelope(x, y, s, name, a, key) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(a);
  cut(rect(-70 * s, -48 * s, 140 * s, 96 * s, 3), GH.seed, { key: key + 'e', sb: 6, sy: 4, pat: pat.lines('rgba(150,110,60,0.18)', 14 * s, 50 * s) });
  cut([[-70 * s, -48 * s], [70 * s, -48 * s], [0, -8 * s]], '#e6d6b2', { key: key + 'f', shadow: false });
  handText(name, -52 * s, 30 * s, 26 * s, PAL.ink, { key: key + 'n' });
  ctx.restore();
}
function ledger(x, y, s, key) {
  cut([[x - 230 * s, y + 10], [x, y - 6], [x + 230 * s, y + 10], [x + 236 * s, y + 150 * s], [x, y + 138 * s], [x - 236 * s, y + 150 * s]], '#7a3f2a', { key: key + 'c', sb: 10 });
  cut([[x - 215 * s, y], [x - 4, y - 12], [x - 4, y + 128 * s], [x - 220 * s, y + 138 * s]], PAL.paper, { key: key + 'l', shadow: false, pat: pat.lines('rgba(70,110,160,0.35)', 15 * s, 18) });
  cut([[x + 4, y - 12], [x + 215 * s, y], [x + 220 * s, y + 138 * s], [x + 4, y + 128 * s]], PAL.paper, { key: key + 'r', shadow: false, pat: pat.lines('rgba(70,110,160,0.35)', 15 * s, 18) });
  ink([[x - 60 * s, y + 4], [x - 60 * s, y + 130 * s]], { w: 2, color: 'rgba(200,70,70,0.6)', key: key + 'm' });
  for (let i = 0; i < 5; i++) handText(['3', '7', '12', '4', '9'][i], x - 50 * s, y + 30 * s + i * 22 * s, 18 * s, '#2e4a7a', { key: key + 'n' + i });
}
function bell(x, y, s, ring, key) {
  ink([[x, y - 70 * s], [x, y - 30 * s]], { w: 4, color: GH.frame, key: key + 'h' });
  cut(rect(x - 40 * s, y - 80 * s, 80 * s, 14 * s, 4), GH.brassD, { key: key + 'b', sb: 4 });
  ctx.save(); ctx.translate(x, y - 30 * s); ctx.rotate(ring ? Math.sin(TT * 12) * 0.32 : 0);
  cut([[-12 * s, 0], [12 * s, 0], [30 * s, 46 * s], [44 * s, 66 * s], [-44 * s, 66 * s], [-30 * s, 46 * s]], GH.brass, { key: key + 'c', crayon: GH.brassD, crAl: 0.35, sb: 6 });
  dot(0, 72 * s, 9 * s, GH.brassD);
  ctx.restore();
  if (ring) for (let i = 0; i < 3; i++) { const a = -0.6 + i * 0.35; ink(arcPts(x, y + 10 * s, (70 + i * 18) * s, a - 0.25, a + 0.25, 6), { w: 4, color: '#fff3c8', key: key + 'w' + i }); ink(arcPts(x, y + 10 * s, (70 + i * 18) * s, Math.PI - a - 0.25, Math.PI - a + 0.25, 6), { w: 4, color: '#fff3c8', key: key + 'v' + i }); }
}
function seedling(x, y, s, h, key, pot = '#b5653b') {
  for (let i = 0; i < 2; i++) cut(rot(ellipsePts(x + (i ? 16 : -16) * s, y - h * s, 18 * s, 9 * s, 0, 12), x, y - h * s, i ? -0.4 : 0.4), i ? PAL.green : PAL.greenD, { key: key + 'l' + i, sb: 4, sy: 3 });
  ink([[x, y - 6 * s], [x, y - h * s]], { w: 4 * s, color: PAL.greenD, key: key + 's' });
  cut([[x - 30 * s, y - 8 * s], [x + 30 * s, y - 8 * s], [x + 22 * s, y + 34 * s], [x - 22 * s, y + 34 * s]], pot, { key: key + 'p', sb: 5 });
}
// a tall plant: a stem with leaves and an optional flower head
function stalk(x, y, h, s, key, o = {}) {
  const R = RNG('st', key), P = []; for (let k = 0; k <= 8; k++) P.push([x + Math.sin(k * 0.7 + R.f() * 3) * 14 * s, y - k / 8 * h]);
  ink(P, { w: 7 * s, color: PAL.greenD, key: key + 's' });
  for (let k = 1; k < 8; k++) { const [px, py] = P[k], side = k % 2 ? 1 : -1, L = (54 - k * 2) * s; cut(rot(ellipsePts(px + side * L * 0.5, py, L * 0.55, 15 * s, 0, 14), px, py, side * -0.5), k % 3 ? PAL.green : PAL.greenD, { key: key + 'l' + k, sb: 5, sy: 4 }); }
  if (o.flower) flower(P[8][0], P[8][1], o.fs ?? s, o.flower, key + 'f', o.petals ?? 6);
}
function flower(x, y, s, c, key, n = 6) {
  for (let p = 0; p < n; p++) { const a = p / n * TAU; cut(ellipsePts(x + Math.cos(a) * 26 * s, y + Math.sin(a) * 26 * s, 22 * s, 13 * s, a, 14), c, { key: key + p, sb: 4, sy: 3 }); }
  cut(ellipsePts(x, y, 15 * s, 15 * s, 0, 14), c === PAL.yellow ? '#8a5a2a' : PAL.yellow, { key: key + 'm', shadow: false });
}
function vine(P, s, key, flowers) {
  ink(P, { w: 6 * s, color: PAL.greenD, key: key + 'v' });
  for (let k = 1; k < P.length; k++) { const [px, py] = P[k]; cut(ellipsePts(px + 18 * s, py + 14 * s, 22 * s, 12 * s, 0.7 + k, 12), k % 2 ? PAL.green : PAL.greenD, { key: key + 'l' + k, sb: 4, sy: 3 }); if (flowers && k % 2 === 0) flower(px - 10 * s, py + 26 * s, 0.55 * s, flowers[k % flowers.length], key + 'f' + k, 5); }
}
function bench(y, key, top = PAL.wood) {
  // under the bench: a deep shelf in shadow, crates and stacked pots (the caption sits over this dark band)
  cut(rect(-30, y, W + 60, H - y + 40, 0), '#4a3022', { key: key + 'u', shadow: false, tear: 0, shade: false, pat: pat.grainWood('rgba(20,10,5,0.25)') });
  [[200, 1.0], [640, 0.8], [1290, 0.9], [1720, 1.0]].forEach(([x, s], i) => cut(rect(x - 110 * s, 900, 220 * s, 150 * s, 4), '#6a4630', { key: key + 'cr' + i, sb: 8, pat: pat.stripes('rgba(25,12,6,0.35)', 6, 50 * s, Math.PI / 2) }));
  [[420, 940], [470, 925], [1000, 950], [1530, 935]].forEach(([x, yy], i) => cut([[x - 40, yy], [x + 40, yy], [x + 30, yy + 70], [x - 30, yy + 70]], '#7a4630', { key: key + 'sp' + i, sb: 6 }));
  cut(rect(-30, y, W + 60, 120, 0), top, { key: key + 'b', tear: 0, sy: 8, sb: 18, pat: pat.grainWood('rgba(110,55,20,0.18)') });
  cut(rect(-30, y - 10, W + 60, 30, 3), PAL.woodL, { key: key + 'e', sb: 6, sy: 4 });
  cut(rect(-30, y + 110, W + 60, 28, 3), PAL.woodD, { key: key + 'ap', sb: 10, sy: 6 });
}
function bird(x, y, s, c, key, flap) {
  cut(ellipsePts(x, y, 26 * s, 16 * s, 0, 16), c, { key: key + 'b', sb: 4 });
  cut([[x - 6 * s, y - 4 * s], [x + 10 * s, y - (flap ? 34 : 6) * s], [x + 18 * s, y - 2 * s]], c, { key: key + 'w', sb: 3 });
  cut([[x - 26 * s, y - 4 * s], [x - 38 * s, y + 1 * s], [x - 26 * s, y + 4 * s]], PAL.mustard, { key: key + 'k', shadow: false });
  dot(x - 14 * s, y - 5 * s, 3 * s);
}
function butterfly(x, y, s, c, key) {
  const k = 0.6 + 0.4 * Math.abs(Math.sin(TT * 9 + key.length));
  cut(ellipsePts(x - 16 * s * k, y - 6 * s, 16 * s * k, 20 * s, -0.3, 12), c, { key: key + 'a', sb: 3 });
  cut(ellipsePts(x + 16 * s * k, y - 6 * s, 16 * s * k, 20 * s, 0.3, 12), c, { key: key + 'b', sb: 3 });
  ink([[x, y - 18 * s], [x, y + 12 * s]], { w: 4 * s, color: PAL.ink, key: key + 'c' });
}

// ---------------------------------------------------------------------
// 1. DAWN (intro, about 0:05): "Light on the glass..." Rain on blue-grey glass; the first warm light breaks in, top right.
// ---------------------------------------------------------------------
function sceneDawn() {
  roof(150, 190, '#4d6178', 'rgba(255,255,255,0.06)', 'dawn');
  glassWall(180, 660, 8, (x, y, w, h, i, r, c) => {
    const lit = c >= 6 && r === 0 ? '#f0c878' : c >= 5 && r <= 1 ? '#c9b48e' : '#7c93ab';
    cut(rect(x, y, w, h, 2), lit, { key: 'pane' + i, shadow: false, tear: 0.3, shade: true, pat: (bb) => {
      const R = RNG('rain', i); ctx.strokeStyle = 'rgba(230,240,250,0.45)'; ctx.lineWidth = 2.2; ctx.beginPath();
      for (let k = 0; k < 9; k++) { const rx = R.r(bb.x0, bb.x1), ry = mod(R.r(bb.y0, bb.y1) + TT * 60, bb.y1 - bb.y0) + bb.y0; ctx.moveTo(rx, ry); ctx.lineTo(rx + 3, ry + R.r(14, 34)); } ctx.stroke();
      for (let k = 0; k < 6; k++) dot(R.r(bb.x0, bb.x1), R.r(bb.y0, bb.y1), R.r(3, 6), 'rgba(235,244,252,0.55)');
    } });
  });
  // the light breaking through: warm shafts from the top right
  [[1880, 160, 1260, 660, 1480, 660], [1720, 160, 1080, 660, 1210, 660]].forEach(([x0, y0, x1, y1, x2, y2], i) => cut([[x0 - 60, y0], [x0 + 30, y0], [x2, y2], [x1, y1]], i ? '#d8bf8a' : '#e8cc8c', { key: 'shaft' + i, shadow: false, tear: 0.6, grain: 0.6 }));
  // the door, left, unlatched and just ajar; the brass bell beside it
  cut(rect(40, 220, 250, 450, 6), GH.frameL, { key: 'door', sb: 14 });
  cut(rect(64, 244, 202, 190, 2), '#8fa6bd', { key: 'doorg1', shadow: false, pat: pat.stripes('rgba(230,240,250,0.35)', 2, 26, 0.15) });
  cut(rect(64, 452, 202, 190, 2), '#8fa6bd', { key: 'doorg2', shadow: false, pat: pat.stripes('rgba(230,240,250,0.35)', 2, 26, 0.15) });
  dot(250, 460, 10, GH.brass);
  bell(360, 300, 0.9, false, 'bellD');
  // the snail on the glass, a moth at the lamp (background life)
  cut(ellipsePts(980, 560, 18, 14, 0, 14), '#d9b98a', { key: 'snail', sb: 3, pat: pat.dots('rgba(120,80,40,0.35)', 3, 9) });
  cut(capsulePts(950, 576, 1000, 576, 9), '#a7a07e', { key: 'snailb', shadow: false });
  // the workbench, lamp-warm
  bench(690, 'dawn');
    cut(ellipsePts(1640, 706, 70, 18, 0, 24), PAL.lamp, { key: 'lbase' });
  cut(capsulePts(1640, 700, 1700, 470, 16), '#c9a24a', { key: 'larm' });
  cut([[1650, 490], [1690, 410], [1820, 410], [1860, 490]], PAL.lamp, { key: 'lshade' });
  cut(ellipsePts(1755, 494, 70, 12, 0, 18), '#ffe7a6', { key: 'bulb', shadow: false });
  [[1560, 470], [1590, 430]].forEach(([x, y], i) => cut(ellipsePts(x + Math.sin(TT * 9 + i) * 8, y, 12, 7, 0.4, 10), '#efe3cf', { key: 'moth' + i, sb: 3 }));
  // on the bench: the ledger open wide, seed envelopes labelled by hand, a mug, seedlings
  cut(ellipsePts(1700, 740, 240, 40, 0, 30), '#d9a06a', { key: 'lampPool', shadow: false, tear: 0.4, grain: 0.5 });
  ledger(1180, 704, 0.72, 'ledD');
  envelope(560, 770, 1, 'okra', -0.12, 'e1');
  envelope(720, 745, 1, 'basil', 0.08, 'e2');
  envelope(450, 735, 0.9, 'marigold', 0.18, 'e3');
  mug(1520, 668, 0.85, PAL.teal, 'mugD');
  [[180, 690], [270, 700], [1900 - 120, 700]].forEach(([x, y], i) => seedling(x, y, 1, 70 + i * 6, 'sd' + i));
  // the cat, asleep on a stool by the door
  cat(170, 646, 0.7, PAL.charcoal, 'catD');
  // a hand (brown skin) resting on the ledger page, pen in hand
  hand(1290, 745, 0.55, -2.6, GH.skin, '#3f6f8f', { key: 'handD' });
  cut(capsulePts(1262, 718, 1212, 668, 5), PAL.ink, { key: 'pen', shadow: false });
}

// ---------------------------------------------------------------------
// 2. CHORUS 1: "This is abundance, an open room," The glass turns gold, the roof vents open, the plants are taller.
// ---------------------------------------------------------------------
function sceneChorus() {
  roof(150, 190, '#f2d38e', 'rgba(255,255,255,0.22)', 'cho');
  cut(ellipsePts(1500, 120, 150, 150, 0, 40), '#fff1b8', { key: 'sunC', shadow: false, crayon: '#f6cf55', crAl: 0.3 });
  glassWall(180, 660, 8, (x, y, w, h, i, r, c) => {
    const open = r === 0 && c % 2 === 1;
    cut(rect(x, y, w, h, 2), open ? '#fbe6a8' : r === 0 ? '#f4cf7c' : '#efc36a', { key: 'paneC' + i, shadow: false, tear: 0.3, pat: pat.stripes('rgba(255,250,225,0.32)', 6, 70, 0.5) });
    if (open) cut([[x, y], [x + w, y], [x + w + 10, y - 40], [x - 10, y - 40]], '#f7dc95', { key: 'vent' + i, sb: 6, sy: 6 });
  }, '#5a6a54');
  // rays of light across the room
  [[1440, 140, 820, 690, 1060, 690], [1560, 140, 1300, 690, 1460, 690]].forEach(([x0, y0, x1, y1, x2, y2], i) => cut([[x0 - 50, y0], [x0 + 50, y0], [x2, y2], [x1, y1]], i ? '#f8e3a3' : '#fae9b4', { key: 'rayC' + i, shadow: false, tear: 0.6, grain: 0.5 }));
  // plants grown since the verse: tomato vines up the frame, beans, a fern hanging
  stalk(120, 690, 430, 1, 'tC1', { flower: PAL.yellow, fs: 0.7 });
  stalk(230, 690, 360, 1, 'tC2');
  stalk(1830, 690, 420, 1, 'tC3', { flower: PAL.pink, fs: 0.7 });
  vine([[0, 260], [90, 230], [200, 250], [320, 225], [440, 245], [560, 222]], 1, 'vC', null);
  ink([[760, 40], [760, 170]], { w: 3, color: GH.frame, key: 'fernh' });
  for (let i = 0; i < 8; i++) { const a = Math.PI / 2 + (i - 3.5) * 0.28; cut(rot(ellipsePts(760 + Math.cos(a) * 60, 210 + Math.sin(a) * 60, 70, 16, 0, 14), 760 + Math.cos(a) * 60, 210 + Math.sin(a) * 60, a), i % 2 ? PAL.green : PAL.greenD, { key: 'fern' + i, sb: 5 }); }
  cut(ellipsePts(760, 190, 50, 34, 0, 20), '#b5653b', { key: 'fernp' });
  // the door now open into the room, the bell ringing
  cut(rect(40, 220, 250, 450, 6), '#fdf1c6', { key: 'doorO', shadow: false, pat: pat.stripes('rgba(255,255,255,0.4)', 8, 60, 0.4) });
  cut([[40, 220], [-60, 250], [-60, 650], [40, 670]], '#6f7f68', { key: 'doorLeaf', sb: 10 });
  bell(360, 300, 0.9, true, 'bellC');
  // birds on the roof bar, a bee, a butterfly (background life)
  bird(1120, 168, 1, PAL.blue, 'b1', false); bird(1210, 172, 0.9, PAL.teal, 'b2', true);
  butterfly(560, 470, 1, PAL.purple, 'bfC');
  cut(ellipsePts(1010, 420, 12, 9, 0, 10), PAL.yellow, { key: 'bee', sb: 3, pat: pat.stripes(PAL.ink, 3, 8) });
  // the bench: the ledger closed, envelopes opened, seedlings now leafy in a row
  bench(690, 'cho');
  for (let i = 0; i < 6; i++) plant(470 + i * 150, 700, 0.62, [PAL.blue, '#b5653b', PAL.teal][i % 3], 'plC' + i);
  cut(rect(1090, 656, 170, 44, 6), '#7a3f2a', { key: 'ledC', sb: 8 });
  envelope(1150, 630, 0.7, 'basil', -0.1, 'e4');
  // the singer at work: brown-skinned, smiling, a watering can, standing right of centre, face clear of the caption band
  person(1560, 520, 0.95, { skin: GH.skin, hair: GH.hair, shirt: PAL.teal, mood: 'happy', key: 'pC', shirtPat: pat.dots('rgba(255,255,255,0.2)', 5, 30) });
  cut([[1330, 560], [1440, 560], [1430, 660], [1340, 660]], '#8aa2a8', { key: 'can', sb: 8 });
  cut(capsulePts(1340, 590, 1250, 520, 10), '#8aa2a8', { key: 'spout', sb: 4 });
  for (let i = 0; i < 6; i++) dot(1236 - i * 14 + Math.sin(i) * 6, 530 + i * 18, 4, '#cfe6f2');
  hand(1460, 600, 0.5, Math.PI, GH.skin, PAL.teal, { key: 'hC' });
}

// ---------------------------------------------------------------------
// 3. FINAL CHORUS (3:42 on, key change): everything in bloom, the glass door swung outward onto the morning field.
// ---------------------------------------------------------------------
function sceneBloom() {
  roof(150, 190, '#fbe3a1', 'rgba(255,255,255,0.3)', 'blo');
  glassWall(180, 660, 8, (x, y, w, h, i, r, c) => {
    cut(rect(x, y, w, h, 2), r === 0 ? '#fff0bf' : '#fbe2a0', { key: 'paneB' + i, shadow: false, tear: 0.3, pat: pat.stripes('rgba(255,255,255,0.35)', 6, 64, 0.5) });
  }, '#6d7b5c');
  // the doorway, centre: the door swung outward, the field and the sun beyond
  const dx = 760, dy = 200, dw = 400, dh = 490;
  cut(rect(dx - 24, dy - 24, dw + 48, dh + 40, 6), '#6d7b5c', { key: 'dframe', sb: 14 });
  cut(rect(dx, dy, dw, dh, 2), PAL.sky, { key: 'sky', shadow: false, tear: 0 });
  ctx.save(); trace(rect(dx, dy, dw, dh, 2), true); ctx.clip();
  cut(ellipsePts(dx + 290, dy + 130, 70, 70, 0, 30), PAL.yellow, { key: 'sunB', crayon: '#e6b23a', sb: 6 });
  for (let k = 0; k < 10; k++) { const a = k / 10 * TAU + TT * 0.2; cut(capsulePts(dx + 290 + Math.cos(a) * 92, dy + 130 + Math.sin(a) * 92, dx + 290 + Math.cos(a) * 128, dy + 130 + Math.sin(a) * 128, 12), '#fbe08a', { key: 'sr' + k, shadow: false }); }
  cut([[dx - 20, dy + 330], [dx + 140, dy + 300], [dx + 300, dy + 320], [dx + dw + 20, dy + 290], [dx + dw + 20, dy + dh + 20], [dx - 20, dy + dh + 20]], '#8cc46a', { key: 'hill1', sy: -4, pat: pat.stripes('rgba(255,255,255,0.12)', 4, 22, 0.3) });
  cut([[dx - 20, dy + 400], [dx + 200, dy + 370], [dx + dw + 20, dy + 395], [dx + dw + 20, dy + dh + 20], [dx - 20, dy + dh + 20]], PAL.green, { key: 'hill2', sy: -4 });
  for (let i = 0; i < 9; i++) flower(dx + 30 + i * 44, dy + 440 + (i % 2) * 22, 0.35, [PAL.pink, '#ffffff', PAL.yellow][i % 3], 'ff' + i, 5);
  [[dx + 80, dy + 90], [dx + 140, dy + 120]].forEach(([x, y], i) => bird(x, y, 0.6, PAL.navy, 'bf' + i, i === 0));
  ctx.restore();
  // the door leaf, swung outward (seen edge-on beyond the frame, glass catching the sun)
  cut([[dx + dw, dy], [dx + dw + 150, dy + 40], [dx + dw + 150, dy + dh - 30], [dx + dw, dy + dh]], '#8fa08a', { key: 'leafB', sb: 12, pat: pat.stripes('rgba(255,255,255,0.35)', 8, 40, 0.3) });
  bell(dx - 80, 300, 0.9, true, 'bellB');
  // everything in bloom: tall stalks with flowers, vines over the roof with flowers, a sunflower by the door
  stalk(110, 690, 470, 1.1, 'sB1', { flower: PAL.yellow, fs: 1.1, petals: 12 });
  stalk(260, 690, 380, 1, 'sB2', { flower: PAL.pink, fs: 0.8 });
  stalk(420, 690, 300, 0.9, 'sB3', { flower: PAL.purple, fs: 0.7 });
  stalk(1500, 690, 330, 0.9, 'sB4', { flower: '#ffffff', fs: 0.7 });
  stalk(1830, 690, 460, 1.1, 'sB5', { flower: PAL.yellow, fs: 1.1, petals: 12 });
  vine([[0, 230], [110, 210], [230, 232], [350, 205], [470, 228], [600, 204], [700, 224]], 1, 'vB1', [PAL.pink, '#ffffff', PAL.purple]);
  vine([[1220, 226], [1340, 205], [1460, 230], [1580, 206], [1700, 228], [1820, 208], [1930, 226]], 1, 'vB2', [PAL.yellow, PAL.pink, '#ffffff']);
  // falling petals, butterflies (background life)
  for (let i = 0; i < 14; i++) { const R = RNG('pet', i), x = R.r(0, W), y = mod(R.r(0, 700) + TT * 40, 700); cut(ellipsePts(x, y, 9, 5, R.r(0, 3), 8), [PAL.pink, '#ffffff', PAL.yellow][i % 3], { key: 'pt' + i, sb: 3, sy: 3 }); }
  butterfly(620, 420, 1, PAL.orange === PAL.orange ? PAL.purple : PAL.purple, 'bfB1');
  butterfly(1330, 380, 0.9, PAL.pink, 'bfB2');
  // the bench, full: pots in flower, a basket of harvest, envelopes of saved seed
  bench(690, 'blo');
  for (let i = 0; i < 4; i++) { plant(200 + i * 140, 700, 0.6, [PAL.teal, '#b5653b'][i % 2], 'plB' + i); flower(200 + i * 140, 610, 0.5, [PAL.pink, PAL.yellow, '#ffffff', PAL.purple][i], 'pf' + i, 6); }
  cut([[1300, 650], [1480, 650], [1460, 710], [1320, 710]], '#c08048', { key: 'basket', sb: 8, pat: pat.gingham('rgba(120,60,20,0.25)', 8) });
  [[1340, 640, '#d8503c'], [1390, 632, '#e6a23a'], [1440, 642, '#d8503c'], [1365, 615, PAL.green]].forEach(([x, y, c], i) => cut(ellipsePts(x, y, 28, 24, 0, 16), c, { key: 'fr' + i, sb: 4 }));
  envelope(1650, 720, 0.75, 'save', 0.1, 'e5');
  envelope(1760, 735, 0.75, 'share', -0.08, 'e6');
  // the singer in the open doorway, arms wide, facing the morning (brown-skinned), face high and clear of the caption band
  cut(capsulePts(960, 520, 820, 430, 26), PAL.mustard, { key: 'armL', sb: 6 });
  cut(capsulePts(960, 520, 1100, 430, 26), PAL.mustard, { key: 'armR', sb: 6 });
  cut(ellipsePts(812, 424, 26, 22, 0, 14), GH.skin, { key: 'handL', sb: 4 });
  cut(ellipsePts(1108, 424, 26, 22, 0, 14), GH.skin, { key: 'handR', sb: 4 });
  person(960, 520, 0.85, { skin: GH.skin, hair: GH.hair, shirt: PAL.mustard, mood: 'happy', key: 'pB', shirtPat: pat.stripes('rgba(255,255,255,0.18)', 6, 26) });
}
