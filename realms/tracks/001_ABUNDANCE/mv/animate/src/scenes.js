// =====================================================================
//  REALMS 001 ABUNDANCE — one greenhouse workshop, three moments.
//  The caption band (x 380–1540, y 800–960) stays clear of faces and the key action; NDCH captions are added after.
// =====================================================================
// a slightly more masculine pass (owner, 30 Nov): iron frame, earth tones, work shirts, tools, fewer blossoms
const MAS = { forest: '#3e5a3a', denim: '#3f5f7f', walnut: '#6b4a32', rust: '#a9532c', ochre: '#c98a2b', gold: '#e2b24a', iron: '#4a5459', leather: '#6e4630', leatherD: '#563624' };
const GH = { frame: '#2b3438', frameL: '#46535a', brass: '#c9a24a', brassD: '#9c7a2e', seed: '#f1e6cc', skin: PAL.skin3, skinL: PAL.skin2, hair: '#231a16' };

// the glass wall: panes on an iron frame, each pane filled by paneFill(x, y, w, h, i)
// people stand behind the bench: clip them at its top edge so nothing of theirs crosses the caption band
// a working gardener: broad shoulders under the shirt, a canvas apron over it
function worker(x, y, s, o) {
  cut(rect(x - 152 * s, y + 6 * s, 304 * s, 330 * s, 64 * s), o.shirt, { key: o.key + 'sh', pat: o.shirtPat });
  person(x, y, s, o);
  if (o.apron === false) return;
  ink([[x - 64 * s, y + 74 * s], [x - 26 * s, y - 2 * s]], { w: 9 * s, color: '#3b2e24', key: o.key + 'st1' });
  ink([[x + 64 * s, y + 74 * s], [x + 26 * s, y - 2 * s]], { w: 9 * s, color: '#3b2e24', key: o.key + 'st2' });
  cut(rect(x - 86 * s, y + 70 * s, 172 * s, 270 * s, 14 * s), '#5b4a3a', { key: o.key + 'ap', sb: 6, pat: pat.stripes('rgba(255,255,255,0.06)', 2, 9, 0.2) });
  cut(rect(x - 46 * s, y + 130 * s, 92 * s, 64 * s, 8 * s), '#4b3c2f', { key: o.key + 'pk', shadow: false });
}
function behind(fn, y = 694) { ctx.save(); ctx.beginPath(); ctx.rect(-50, -50, W + 100, y + 50); ctx.clip(); fn(); ctx.restore(); }
function glassWall(top, bottom, cols, paneFill, frame = GH.frame) {
  cut(rect(-30, top - 20, W + 60, bottom - top + 40, 0), frame, { key: 'gframe', shadow: false, tear: 0, shade: false });
  const pw = (W + 40) / cols, rows = 3;
  for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
    const x = -20 + c * pw + 13, h = (bottom - top) / rows, y = top + r * h + 13;
    paneFill(x, y, pw - 26, h - 26, r * cols + c, r, c);
  }
  for (let r = 0; r <= rows; r++) for (let c = 0; c <= cols; c++) dot(-20 + c * pw, top + r * (bottom - top) / rows, 5.5, '#151b1e');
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
  cut(rect(-30, y, W + 60, 62, 0), top, { key: key + 'b', tear: 0, sy: 8, sb: 18, pat: pat.grainWood('rgba(110,55,20,0.18)') });
  cut(rect(-30, y - 10, W + 60, 30, 3), PAL.woodL, { key: key + 'e', sb: 6, sy: 4 });
  cut(rect(-30, y + 54, W + 60, 24, 3), PAL.woodD, { key: key + 'ap', sb: 10, sy: 6 });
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
  envelope(560, 770, 1, 'sunflower', -0.12, 'e1');
  envelope(720, 745, 1, 'basil', 0.08, 'e2');
  envelope(450, 735, 0.9, 'marigold', 0.18, 'e3');
  mug(1520, 668, 0.85, MAS.iron, 'mugD');
  spade(1800, 690, 0.95, 0.12, 'spD');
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
  sunflower(340, 690, 400, 0.85, 'tC1', { bud: true });
  stalk(230, 690, 360, 1, 'tC2');
  sunflower(1830, 690, 380, 0.85, 'tC3', { bud: true });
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
  cut(ellipsePts(1010, 420, 12, 9, 0, 10), PAL.yellow, { key: 'bee', sb: 3, pat: pat.stripes(PAL.ink, 3, 8) });
  // the bench: the ledger closed, envelopes opened, seedlings now leafy in a row
  bench(690, 'cho');
  for (let i = 0; i < 6; i++) plant(470 + i * 150, 700, 0.62, [MAS.iron, '#b5653b', MAS.walnut][i % 3], 'plC' + i);
  cut(rect(1090, 656, 170, 44, 6), '#7a3f2a', { key: 'ledC', sb: 8 });
  envelope(1150, 630, 0.7, 'basil', -0.1, 'e4');
  // the singer at work: brown-skinned, smiling, a watering can, standing right of centre, face clear of the caption band
  behind(() => worker(1560, 520, 0.95, { skin: GH.skin, hair: GH.hair, shirt: MAS.forest, mood: 'happy', beard: true, key: 'pC', shirtPat: pat.gingham('rgba(20,30,20,0.28)', 14) }));
  cut([[1330, 560], [1440, 560], [1430, 660], [1340, 660]], '#8aa2a8', { key: 'can', sb: 8 });
  cut(capsulePts(1340, 590, 1250, 520, 10), '#8aa2a8', { key: 'spout', sb: 4 });
  for (let i = 0; i < 6; i++) dot(1236 - i * 14 + Math.sin(i) * 6, 530 + i * 18, 4, '#cfe6f2');
  hand(1460, 600, 0.5, Math.PI, GH.skin, MAS.forest, { key: 'hC' });
  rope(1200, 690, 1, 'ropeC');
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
  for (let i = 0; i < 8; i++) sunHead(dx + 30 + i * 50, dy + 360 + (i % 2) * 20, 0.38, 'ff' + i, 0);
  [[dx + 80, dy + 90], [dx + 140, dy + 120]].forEach(([x, y], i) => bird(x, y, 0.6, PAL.navy, 'bf' + i, i === 0));
  ctx.restore();
  // the door leaf, swung outward (seen edge-on beyond the frame, glass catching the sun)
  cut([[dx + dw, dy], [dx + dw + 150, dy + 40], [dx + dw + 150, dy + dh - 30], [dx + dw, dy + dh]], '#8fa08a', { key: 'leafB', sb: 12, pat: pat.stripes('rgba(255,255,255,0.35)', 8, 40, 0.3) });
  bell(dx - 80, 300, 0.9, true, 'bellB');
  // everything in bloom: tall stalks with flowers, vines over the roof with flowers, a sunflower by the door
  sunflower(110, 690, 520, 1.15, 'sB1', { tilt: 0.15 });
  sunflower(300, 690, 400, 0.95, 'sB2', { tilt: 0.1 });
  sunflower(470, 690, 330, 0.8, 'sB3', { bud: true });
  sunflower(1500, 690, 360, 0.9, 'sB4', { tilt: -0.08 });
  sunflower(1830, 690, 500, 1.15, 'sB5', { tilt: -0.15 }); sunflower(1660, 690, 390, 0.9, 'sB6', { tilt: -0.1 });
  vine([[0, 230], [110, 210], [230, 232], [350, 205], [470, 228], [600, 204], [700, 224]], 1, 'vB1', null);
  vine([[1220, 226], [1340, 205], [1460, 230], [1580, 206], [1700, 228], [1820, 208], [1930, 226]], 1, 'vB2', null);
  // falling petals, butterflies (background life)
  for (let i = 0; i < 14; i++) { const R = RNG('pet', i), x = R.r(0, W), y = mod(R.r(0, 700) + TT * 40, 700); cut(ellipsePts(x, y, 9, 5, R.r(0, 3), 8), [SUN.petal, SUN.petalD, MAS.ochre][i % 3], { key: 'pt' + i, sb: 3, sy: 3 }); }
  bird(620, 300, 1, PAL.blue, 'bfB1', true);
  
  // the bench, full: pots in flower, a basket of harvest, envelopes of saved seed
  bench(690, 'blo');
  for (let i = 0; i < 4; i++) { plant(200 + i * 140, 700, 0.6, [MAS.iron, '#b5653b'][i % 2], 'plB' + i); }
  cut([[1300, 650], [1480, 650], [1460, 710], [1320, 710]], '#c08048', { key: 'basket', sb: 8, pat: pat.gingham('rgba(120,60,20,0.25)', 8) });
  [[1340, 640, '#d8503c'], [1390, 632, '#e6a23a'], [1440, 642, '#d8503c'], [1365, 615, PAL.green]].forEach(([x, y, c], i) => cut(ellipsePts(x, y, 28, 24, 0, 16), c, { key: 'fr' + i, sb: 4 }));
  envelope(1650, 720, 0.75, 'save', 0.1, 'e5');
  envelope(1760, 735, 0.75, 'share', -0.08, 'e6');
  spade(640, 690, 1.0, -0.12, 'spB');
  // the singer in the open doorway, arms wide, facing the morning (brown-skinned), face high and clear of the caption band
  cut(capsulePts(960, 520, 820, 430, 26), MAS.denim, { key: 'armL', sb: 6 });
  cut(capsulePts(960, 520, 1100, 430, 26), MAS.denim, { key: 'armR', sb: 6 });
  cut(ellipsePts(812, 424, 26, 22, 0, 14), GH.skin, { key: 'handL', sb: 4 });
  cut(ellipsePts(1108, 424, 26, 22, 0, 14), GH.skin, { key: 'handR', sb: 4 });
  behind(() => worker(960, 520, 0.85, { skin: GH.skin, hair: GH.hair, shirt: MAS.denim, mood: 'happy', beard: true, key: 'pB', shirtPat: pat.stripes('rgba(255,255,255,0.1)', 3, 12, 0.8) }));
}

// =====================================================================
//  FULL SONG (storyboard v1): sunflowers grow through the song; helpers for close-ups, people and props.
// =====================================================================
const SUN = { petal: '#f4c430', petalD: '#e0a020', disk: '#5a3a1e', diskD: '#3a2412', seed: '#4b4440', seedL: '#d9d2c4' };
function sunHead(x, y, s, key, tilt = 0) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(tilt);
  for (let p = 0; p < 18; p++) { const a = p / 18 * TAU; cut(ellipsePts(Math.cos(a) * 52 * s, Math.sin(a) * 52 * s, 30 * s, 11 * s, a, 12), p % 2 ? SUN.petal : SUN.petalD, { key: key + 'p' + p, sb: 4, sy: 3 }); }
  cut(ellipsePts(0, 0, 38 * s, 38 * s, 0, 24), SUN.disk, { key: key + 'd', sb: 5, pat: pat.dots(SUN.diskD, 3 * s, 9 * s) });
  ctx.restore();
}
function sunflower(x, y, h, s, key, o = {}) {
  const R = RNG('sf', key), P = []; for (let k = 0; k <= 8; k++) P.push([x + Math.sin(k * 0.6 + R.f() * 2) * 10 * s, y - k / 8 * h]);
  ink(P, { w: 10 * s, color: PAL.greenD, key: key + 's' });
  for (let k = 2; k < 8; k += 1) { const [px, py] = P[k], side = k % 2 ? 1 : -1, L = (62 - k * 3) * s;
    cut(rot(ellipsePts(px + side * L * 0.6, py + 6 * s, L * 0.62, 26 * s, 0, 16), px, py, side * -0.35), k % 2 ? PAL.green : PAL.greenD, { key: key + 'l' + k, sb: 5, sy: 4 }); }
  const [hx, hy] = P[8];
  if (o.bud) { cut(ellipsePts(hx, hy - 10 * s, 22 * s, 28 * s, 0, 16), PAL.greenD, { key: key + 'b', sb: 4 }); for (let i = 0; i < 5; i++) cut(ellipsePts(hx + (i - 2) * 8 * s, hy - 34 * s, 5 * s, 10 * s, 0, 8), SUN.petal, { key: key + 'bp' + i, shadow: false }); }
  else sunHead(hx, hy - 20 * s, s, key + 'h', o.tilt ?? 0);
}
function seed(x, y, s, a, key) { cut(rot(ellipsePts(x, y, 8 * s, 14 * s, 0, 10), x, y, a), SUN.seed, { key: key, sb: 2, sy: 2, pat: pat.stripes(SUN.seedL, 1.4 * s, 5 * s, Math.PI / 2) }); }
// a close-up tabletop: warm wood from y0 to y1, then the dark front edge where captions sit
function tabletop(y0, y1, key, wood = PAL.wood) {
  cut(rect(-30, y0, W + 60, y1 - y0 + 10, 0), wood, { key: key + 't', tear: 0, shade: false, shadow: false, pat: pat.grainWood('rgba(110,55,20,0.2)') });
  cut(rect(-30, y1, W + 60, H - y1 + 40, 0), '#3e281c', { key: key + 'f', tear: 0, shadow: false, shade: false, pat: pat.grainWood('rgba(15,8,4,0.3)') });
  cut(rect(-30, y1 - 8, W + 60, 22, 3), PAL.woodD, { key: key + 'e', sb: 8, sy: 5 });
}
// a strip of glass at the top of a close-up, lit by `light` (0 dawn blue … 1 full gold)
function glassStrip(y1, light, key) {
  const c = light < 0.3 ? '#7c93ab' : light < 0.6 ? '#c9b48e' : light < 0.85 ? '#efc36a' : '#fbe2a0';
  cut(rect(-30, -30, W + 60, y1 + 50, 0), GH.frame, { key: key + 'fr', shadow: false, tear: 0, shade: false });
  for (let c2 = 0; c2 < 6; c2++) cut(rect(-20 + c2 * 330 + 10, -20, 310, y1 - 10, 2), c, { key: key + 'p' + c2, shadow: false, tear: 0.3, pat: pat.stripes('rgba(255,250,225,0.3)', 6, 70, 0.5) });
}
function openHand(x, y, s, flip, key, sleeve = '#3f6f8f') {
  const f = flip ? -1 : 1;
  cut(capsulePts(x + f * 60 * s, y + 260 * s, x + f * 20 * s, y + 40 * s, 110 * s, 4), sleeve, { key: key + 's' });
  cut(ellipsePts(x, y, 120 * s, 70 * s, f * 0.2, 26, 0, Math.PI), GH.skin, { key: key + 'p', sb: 6 });
  cut(ellipsePts(x, y, 120 * s, 22 * s, f * 0.2, 26), '#9a6444', { key: key + 'c', shadow: false });
  cut(ellipsePts(x - f * 118 * s, y - 18 * s, 30 * s, 18 * s, f * -0.7, 14), GH.skin, { key: key + 't', sb: 4 });
}
function neighbour(x, y, s, key) { behind(() => worker(x, y, s, { skin: PAL.skin2, hair: '#d6d2cc', shirt: MAS.ochre, mood: 'smile', glasses: true, beard: true, apron: false, key, shirtPat: pat.stripes('rgba(255,255,255,0.16)', 6, 34) })); }
function singer(x, y, s, shirt, key, mood = 'happy', apron = true) { behind(() => worker(x, y, s, { skin: GH.skin, hair: GH.hair, shirt, mood, beard: true, apron, key, shirtPat: pat.gingham('rgba(20,20,15,0.25)', 14) })); }
function harp(x, y, s, key) {
  cut([[x - 70 * s, y], [x + 60 * s, y], [x + 70 * s, y - 20 * s], [x - 60 * s, y - 230 * s], [x - 90 * s, y - 220 * s]], PAL.woodD, { key: key + 'f', sb: 8 });
  for (let i = 0; i < 7; i++) ink([[x - 55 * s + i * 16 * s, y - 14 * s], [x - 64 * s + i * 13 * s, y - (200 - i * 24) * s]], { w: 2, color: '#f3e3b0', key: key + 's' + i });
}
function guitar(x, y, s, a, key) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(a);
  cut(ellipsePts(0, 40 * s, 70 * s, 62 * s, 0, 24), '#c8733a', { key: key + 'b1', sb: 8 });
  cut(ellipsePts(0, -40 * s, 54 * s, 48 * s, 0, 24), '#c8733a', { key: key + 'b2', sb: 6 });
  dot(0, 10 * s, 20 * s, '#3a2412');
  cut(rect(-9 * s, -250 * s, 18 * s, 220 * s, 3), '#5a3a1e', { key: key + 'n', sb: 4 });
  ctx.restore();
}
function chair(x, y, s, key) {
  cut(rect(x - 150 * s, y - 330 * s, 300 * s, 230 * s, 50 * s), MAS.leather, { key: key + 'b', sb: 12, pat: pat.dots('rgba(255,255,255,0.12)', 4, 24) });
  cut(rect(x - 190 * s, y - 150 * s, 380 * s, 120 * s, 30 * s), MAS.leather, { key: key + 's', sb: 10 });
  cut(rect(x - 200 * s, y - 220 * s, 70 * s, 180 * s, 30 * s), MAS.leatherD, { key: key + 'al', sb: 8 });
  cut(rect(x + 130 * s, y - 220 * s, 70 * s, 180 * s, 30 * s), MAS.leatherD, { key: key + 'ar', sb: 8 });
  [[-160, 0], [140, 0]].forEach(([dx], i) => cut(rect(x + dx * s, y - 40 * s, 20 * s, 60 * s, 4), PAL.woodD, { key: key + 'lg' + i, sb: 4 }));
}
function paneWall(light, cols, frame, key, rain) {
  glassWall(180, 660, cols, (x, y, w, h, i, r, c) => {
    const lit = c / cols < light - 0.15 * r;
    cut(rect(x, y, w, h, 2), lit ? (r === 0 ? '#f6d98c' : '#efc87a') : '#9fb2bf', { key: key + i, shadow: false, tear: 0.3, pat: pat.stripes('rgba(255,250,225,0.3)', 6, 70, 0.5) });
  }, frame);
}

// 2. VERSE 1: "Seeds in paper envelopes, each one labeled by hand." Close on the bench: envelopes, a sunflower one being labelled.
function sceneEnvelopes() {
  glassStrip(260, 0.4, 'gsE');
  [[1500, 0, 1100, 260], [1700, 0, 1350, 260]].forEach(([x0, y0, x1, y1], i) => cut([[x0 - 40, y0], [x0 + 40, y0], [x1 + 60, y1], [x1 - 40, y1]], '#e8cc8c', { key: 'shE' + i, shadow: false, tear: 0.6 }));
  tabletop(260, 720, 'ttE');
  cut(ellipsePts(1300, 520, 420, 160, 0, 30), '#d9a06a', { key: 'poolE', shadow: false, tear: 0.4, grain: 0.5 });
  envelope(420, 470, 1.7, 'okra', -0.14, 'eE1');
  envelope(1500, 450, 1.6, 'basil', 0.1, 'eE2');
  envelope(1720, 600, 1.4, 'marigold', -0.06, 'eE3');
  envelope(900, 560, 2.0, 'sunflower', 0.04, 'eE4');
  for (let i = 0; i < 12; i++) { const R = RNG('sdE', i); seed(1120 + R.r(0, 200), 600 + R.r(0, 80), 1.3, R.r(0, 3), 'sdE' + i); }
  // Close-up: two big working hands, one steadying the okra packet, one writing the sunflower label.
  behind(() => {
    hand(560, 640, 1.7, -1.9, GH.skin, MAS.denim, { key: 'hE2' });
    hand(1180, 650, 1.8, -2.55, GH.skin, MAS.denim, { key: 'hE' });
  }, 720);
  cut(capsulePts(1095, 590, 975, 530, 11), PAL.ink, { key: 'penE', shadow: false });
}
// 3. VERSE 1: "Maps on the workbench, a ledger open wide," The garden plan, rows drawn by hand; the ledger beside it.
function sceneLedger() {
  glassStrip(220, 0.5, 'gsL');
  tabletop(220, 720, 'ttL');
  cut(rect(200, 290, 780, 400, 4), PAL.paper, { key: 'map', sb: 14, pat: pat.lines('rgba(70,110,160,0.22)', 30, 30) });
  ['sunflower', 'okra', 'basil', 'beans'].forEach((n, i) => { ink([[260, 380 + i * 90], [900, 380 + i * 90]], { w: 3, color: 'rgba(90,60,40,0.7)', key: 'row' + i }); handText(n, 270, 368 + i * 90, 30, PAL.ink, { key: 'rn' + i }); });
  for (let i = 0; i < 6; i++) sunHead(560 + i * 60, 372, 0.18, 'mapS' + i);
  ink(arcPts(880, 330, 26, 0, TAU, 14), { w: 3, color: '#d08a2a', key: 'mapSun' });
  ledger(1420, 380, 1.5, 'ledL');
  hand(1640, 640, 0.85, -2.3, GH.skin, '#3f6f8f', { key: 'hL' });
  cut(capsulePts(1598, 610, 1540, 540, 8), PAL.ink, { key: 'penL', shadow: false });
  mug(1820, 300, 1.0, MAS.iron, 'mugL');
}
// 4. PRE-CHORUS: "Every window is a question, Every question has a door," The rain has stopped; the singer at the door, hand on the latch.
function scenePreChorus() {
  roof(150, 190, '#8fa2b3', 'rgba(255,255,255,0.12)', 'pre');
  paneWall(0.45, 8, GH.frame, 'paneP');
  [[1880, 160, 900, 660, 1150, 660]].forEach(([x0, y0, x1, y1, x2, y2], i) => cut([[x0 - 60, y0], [x0 + 30, y0], [x2, y2], [x1, y1]], '#efd49a', { key: 'shP' + i, shadow: false, tear: 0.6, grain: 0.6 }));
  cut(rect(40, 220, 250, 450, 6), GH.frameL, { key: 'doorP', sb: 14 });
  cut(rect(64, 244, 202, 400, 2), '#c7d3db', { key: 'doorPg', shadow: false, pat: pat.stripes('rgba(255,255,255,0.4)', 4, 40, 0.3) });
  bell(360, 300, 0.9, false, 'bellP');
  bench(690, 'pre');
  for (let i = 0; i < 5; i++) seedling(820 + i * 170, 700, 1.2, 90 + i * 8, 'sdP' + i);
  spade(1450, 690, 0.95, 0.14, 'spP');
  singer(470, 470, 0.9, MAS.forest, 'pP', 'smile');
  hand(320, 470, 0.5, Math.PI, GH.skin, MAS.forest, { key: 'hP' });
  cat(1600, 650, 0.6, PAL.charcoal, 'catP');
}
// 6. VERSE 2: "Someone's asking for what I know how to make," A neighbour at the open door with a drooping plant; the singer repots it.
function sceneVerse2() {
  roof(150, 190, '#e9cf8e', 'rgba(255,255,255,0.2)', 'v2');
  paneWall(0.8, 8, '#5a6a54', 'paneV');
  for (let i = 0; i < 5; i++) sunflower(700 + i * 150, 690, 260 + i * 10, 0.75, 'sfV' + i, { bud: true });
  cut(rect(40, 220, 250, 450, 6), '#fdf1c6', { key: 'doorV', shadow: false, pat: pat.stripes('rgba(255,255,255,0.4)', 8, 60, 0.4) });
  cut([[40, 220], [-60, 250], [-60, 650], [40, 670]], '#6f7f68', { key: 'leafV', sb: 10 });
  neighbour(250, 480, 0.85, 'nV');
  bench(690, 'v2');
  cut([[300, 600], [420, 600], [400, 690], [320, 690]], '#b5653b', { key: 'potV', sb: 6 });
  ink([[360, 600], [350, 540], [320, 560]], { w: 6, color: '#8a8a3a', key: 'droopV' });
  singer(1500, 480, 0.9, MAS.denim, 'sV', 'happy');
  cut([[1160, 610], [1320, 610], [1300, 700], [1180, 700]], '#b5653b', { key: 'potV2', sb: 6 });
  cut(ellipsePts(1240, 612, 80, 14, 0, 18), '#5a3a26', { key: 'soilV', shadow: false });
  plant(1240, 600, 0.6, '#b5653b', 'plV');
  spade(560, 690, 0.95, -0.1, 'spV');
  hand(1380, 600, 0.5, Math.PI, GH.skin, MAS.denim, { key: 'hV' });
}
// 7. VERSE 2: "Patience is a compound, quiet and slow, Small deposits turning into room to grow." One row, seed to flower, left to right.
function scenePatience() {
  roof(150, 190, '#f2d38e', 'rgba(255,255,255,0.22)', 'pa');
  glassWall(180, 600, 8, (x, y, w, h, i, r, c) => cut(rect(x, y, w, h, 2), r === 0 ? '#f8dc92' : '#f0cc7c', { key: 'paneA' + i, shadow: false, tear: 0.3, pat: pat.stripes('rgba(255,250,225,0.3)', 6, 70, 0.5) }), '#5a6a54');
  for (let k = 0; k < 6; k++) { const a = Math.PI * (1.1 + k * 0.16); cut(ellipsePts(960 + Math.cos(a) * 760, 560 + Math.sin(a) * 380, 26, 26, 0, 16), k === 5 ? '#fff1b8' : 'rgba(255,241,184,0.45)', { key: 'sunA' + k, shadow: false }); }
  cut(rect(-30, 600, W + 60, 180, 0), '#6b4a32', { key: 'bedA', tear: 0, shadow: false, pat: pat.stripes('rgba(40,22,12,0.3)', 4, 40) });
  cut(rect(-30, 770, W + 60, H - 760, 0), '#3e281c', { key: 'frontA', tear: 0, shadow: false, shade: false });
  const xs = [220, 500, 780, 1060, 1340, 1640];
  xs.forEach((x, i) => {
    if (i === 0) for (let k = 0; k < 5; k++) seed(x - 40 + k * 20, 640 + (k % 2) * 8, 1.2, 0.5 * k, 'sA' + k);
    else if (i === 1) seedling(x, 660, 1.1, 60, 'sgA', '#6b4a32');
    else if (i < 5) sunflower(x, 650, 120 + i * 70, 0.6 + i * 0.08, 'sfA' + i, { bud: i < 4 });
    else sunflower(x, 650, 440, 1.0, 'sfA5', { tilt: -0.1 });
  });
  hand(280, 470, 1.5, 1.25, GH.skin, MAS.denim, { key: 'hA' });   // the sowing hand, large: the close-up of this setup
  for (let k = 0; k < 3; k++) seed(300 + k * 14, 560 + k * 30 + mod(TT * 40, 36), 1.7, k, 'fallA' + k);
}
// 8. CHORUS 2 (fuller): sunflowers shoulder-high and open; the neighbour stays; the bell rings.
function sceneChorus2() {
  sceneChorus();
  for (let i = 0; i < 4; i++) sunflower(560 + i * 230, 690, 380 + (i % 2) * 40, 0.9, 'sfC2' + i, { tilt: (i - 1.5) * 0.08 });
  neighbour(1180, 500, 0.75, 'nC2');
}
// 9. INSTRUMENTAL BREAK: guitar and harp trade a melody. The instruments rest by the glass; vines climb, butterflies dance.
function sceneBreak() {
  roof(150, 190, '#f8dc96', 'rgba(255,255,255,0.25)', 'br');
  glassWall(180, 660, 8, (x, y, w, h, i, r, c) => cut(rect(x, y, w, h, 2), r === 0 ? '#fbe6a8' : '#f4d488', { key: 'paneR' + i, shadow: false, tear: 0.3, pat: pat.stripes('rgba(255,250,225,0.3)', 6, 70, 0.5) }), '#5a6a54');
  for (let v = 0; v < 4; v++) { const P = []; for (let k = 0; k <= 8; k++) P.push([180 + v * 480 + Math.sin(k * 0.9 + v + TT * 2) * 60, 660 - k * 58]); vine(P, 0.9, 'vR' + v, null); }
  for (let i = 0; i < 3; i++) bird(420 + i * 520 + Math.sin(TT * 1.2 + i) * 60, 260 + Math.cos(TT * 1.1 + i) * 30, 1.1, [PAL.blue, MAS.rust, PAL.teal][i], 'bdR' + i, mod(TT * 3 + i, 1) < 0.5);
  bench(690, 'br');
  sunflower(1840, 690, 470, 1.1, 'sfR1', { tilt: -0.2 });
  sunflower(90, 690, 440, 1.0, 'sfR2', { tilt: 0.2 });
  harp(760, 690, 1.3, 'harpR');
  guitar(1180, 560, 1.1, 0.25, 'gtrR');
}
// 10. BRIDGE: "Quiet now. What would I do with a free afternoon?" An afternoon chair by the window, one voice, the harp.
function sceneBridge() {
  cut(rect(-30, -30, W + 60, 760, 0), '#8a6446', { key: 'wallB', tear: 0, shadow: false, shade: false, pat: pat.stripes('rgba(40,22,10,0.35)', 4, 96, Math.PI / 2) });
  cut(rect(1080, 100, 640, 520, 6), GH.frame, { key: 'winB', sb: 14 });
  for (let r = 0; r < 2; r++) for (let c = 0; c < 2; c++) cut(rect(1100 + c * 310, 120 + r * 250, 290, 230, 2), r ? '#f6d48c' : '#f2c27a', { key: 'wB' + r + c, shadow: false, tear: 0.3, pat: pat.stripes('rgba(255,250,225,0.3)', 6, 70, 0.5) });
  [[1120, 620, 700, 720], [1700, 620, 1260, 720]].forEach(([x0, y0, x1, y1], i) => cut([[x0, y0], [x0 + 300, y0], [x1 + 300, y1], [x1, y1]], 'rgba(255,226,150,0.5)', { key: 'patchB' + i, shadow: false, tear: 0.4 }));
  sunflower(1830, 760, 560, 1.1, 'sfB', { tilt: -0.35 });
  cut(rect(-30, 720, W + 60, H - 700, 0), '#4a3022', { key: 'floorB', tear: 0, shadow: false, pat: pat.grainWood('rgba(20,10,5,0.25)') });
  chair(700, 760, 1.2, 'chB');
  singer(700, 430, 0.85, MAS.rust, 'sB', 'smile', false);
  cut(rect(560, 560, 280, 90, 6), PAL.paper, { key: 'bookB', sb: 6, pat: pat.lines('rgba(70,110,160,0.3)', 10, 14) });
  cut(rect(260, 560, 160, 200, 8), PAL.woodD, { key: 'tableB', sb: 10 });
  mug(330, 520, 0.9, MAS.iron, 'mugB');
  harp(980, 760, 0.9, 'harpB');
  cat(380, 730, 0.55, PAL.charcoal, 'catB');
}
// 11. BUILD: "Open the door." The glass door swings outward; the morning floods in.
function sceneOpenDoor() {
  cut(rect(-30, -30, W + 60, H + 60, 0), '#e9c27a', { key: 'bgO', tear: 0, shadow: false, shade: false });
  for (let c = 0; c < 6; c++) cut(rect(-20 + c * 330 + 10, 40, 310, 640, 2), '#f4cf7c', { key: 'pO' + c, shadow: false, tear: 0.3, pat: pat.stripes('rgba(255,250,225,0.3)', 6, 70, 0.5) });
  const dx = 620, dy = 60, dw = 680, dh = 680;
  cut(rect(dx - 30, dy - 30, dw + 60, dh + 40, 6), '#6d7b5c', { key: 'frO', sb: 16 });
  cut(rect(dx, dy, dw, dh, 2), '#fff6d8', { key: 'lightO', shadow: false, tear: 0 });
  ctx.save(); trace(rect(dx, dy, dw, dh, 2), true); ctx.clip();
  cut([[dx - 20, dy + 430], [dx + dw + 20, dy + 400], [dx + dw + 20, dy + dh + 20], [dx - 20, dy + dh + 20]], '#9fcf78', { key: 'fieldO', shadow: false });
  for (let i = 0; i < 9; i++) sunHead(dx + 40 + i * 78, dy + 470 + (i % 2) * 24, 0.42, 'fO' + i, 0);
  ctx.restore();
  cut([[dx + dw, dy], [dx + dw + 260, dy + 70], [dx + dw + 260, dy + dh - 60], [dx + dw, dy + dh]], '#8fa08a', { key: 'leafO', sb: 14, pat: pat.stripes('rgba(255,255,255,0.35)', 8, 40, 0.3) });
  hand(dx + dw + 120, 420, 0.9, 0.1, GH.skin, MAS.denim, { key: 'hO' });
  cut(rect(-30, 760, W + 60, H - 740, 0), '#4a3022', { key: 'floorO', tear: 0, shadow: false, pat: pat.grainWood('rgba(20,10,5,0.25)') });
  cut([[dx, 760], [dx + dw, 760], [dx + dw + 300, H + 20], [dx - 300, H + 20]], 'rgba(255,230,160,0.28)', { key: 'spillO', shadow: false, tear: 0.4 });
}
// 13. OUTRO: "Seeds in my hands, light on the glass," Two open hands full of sunflower seed, the bright glass behind.
function sceneSeeds() {
  glassStrip(560, 0.95, 'gsS');
  sunflower(160, 600, 460, 1.0, 'sfS1', { tilt: 0.2 }); sunflower(1760, 600, 480, 1.0, 'sfS2', { tilt: -0.2 });
  tabletop(560, 760, 'ttS', PAL.woodL);
  openHand(800, 560, 1.1, false, 'hS1');
  openHand(1120, 560, 1.1, true, 'hS2');
  for (let i = 0; i < 26; i++) { const R = RNG('sdS', i); seed(800 + R.r(-90, 400), 545 + R.r(-30, 10), 1.6, R.r(0, 3), 'sdS' + i); }
}
// 14. END: "Abundance." The glass, the light, one sunflower; the last second fades back toward the opening dawn for the loop.
function sceneEnd() {
  roof(150, 190, '#fbe3a1', 'rgba(255,255,255,0.3)', 'en');
  glassWall(180, 660, 8, (x, y, w, h, i, r, c) => cut(rect(x, y, w, h, 2), r === 0 ? '#fff0bf' : '#fbe2a0', { key: 'paneN' + i, shadow: false, tear: 0.3, pat: pat.stripes('rgba(255,255,255,0.35)', 6, 64, 0.5) }), '#6d7b5c');
  bench(690, 'en');
  sunflower(960, 690, 520, 1.25, 'sfN', { tilt: 0 });
  envelope(1300, 700, 0.75, 'sunflower', 0.06, 'eN');
  bell(360, 300, 0.9, false, 'bellN');
}

function spade(x, y, s, a, key) {   // leaning, blade down at (x, y)
  ctx.save(); ctx.translate(x, y); ctx.rotate(a);
  cut([[-34 * s, -60 * s], [34 * s, -60 * s], [30 * s, 10 * s], [0, 34 * s], [-30 * s, 10 * s]], '#7d8a90', { key: key + 'b', sb: 6, pat: pat.stripes('rgba(255,255,255,0.15)', 3, 18, 1.2) });
  cut(rect(-8 * s, -330 * s, 16 * s, 280 * s, 4), MAS.walnut, { key: key + 'h', sb: 5, pat: pat.grainWood('rgba(40,20,8,0.3)') });
  cut(rect(-34 * s, -360 * s, 68 * s, 26 * s, 10 * s), MAS.walnut, { key: key + 'g', sb: 4 });
  ctx.restore();
}
function rope(x, y, s, key) { for (let k = 0; k < 4; k++) ink(arcPts(x, y - k * 9 * s, (46 - k * 5) * s, Math.PI, TAU * 1.5, 22), { w: 8 * s, color: k % 2 ? '#b99764' : '#a5814f', key: key + k }); }
