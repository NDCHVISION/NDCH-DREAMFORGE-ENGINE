// =====================================================================
//  src/post.js (NDCH, REALMS 001 ABUNDANCE): the render pass, loaded after kit/morph.js, replacing its renderFrame.
//  - Two formats from one world. ?format=16:9 renders 1920x1080; ?format=9:16 renders 1080x1920. The scenes draw in
//    1920x1080 world coordinates. The 9:16 frame has its own framing and camera path per setup (CAM916) and extends
//    the glass roof above and the dark shelf below, so it is staged for the tall frame, not cropped from the wide one.
//  - Every setup change is a 0.6 s dissolve (XF), never a hard cut and never through black.
//  - Every setup moves: a slow camera path per setup, and a change of direction inside any setup longer than 20 s,
//    so no shot holds still for more than about 20 s (owner's review note 1).
//  - Captions, the flat mark and the title card are not drawn here: the REALMS Remotion template lays them over
//    this picture (world "video"), so the caption law and the title card match every other REALMS video.
// =====================================================================
const PFMT = new URLSearchParams(location.search).get('format') || '16:9';
const TALL = PFMT === '9:16';
const OW = TALL ? 1080 : 1920, OH = TALL ? 1920 : 1080;
{ const cv = document.getElementById('c'); cv.width = OW; cv.height = OH; }
TIMELINE.width = OW; TIMELINE.height = OH; TIMELINE.format = 'realms-plate';
const XF = 0.6;   // dissolve length, seconds
// 9:16: the world at 1.38x, a 783 px wide window on it; world y 0..1080 sits at y 250..1740, the roof above it and the
// dark shelf below, where the captions sit (above the platform UI from y 1500).
const TALL_Z = 1.38, TALL_CY = 250 + 540 * TALL_Z;

// Camera keyframes per setup: [u (0..1 through the setup), zoom, world x, world y at the frame centre].
const CAM16 = {
  dawn:      [[0, 1, 960, 540], [0.55, 1.07, 1150, 440], [1, 1.05, 1060, 470]],
  envelopes: [[0, 1, 960, 540], [1, 1.06, 930, 520]],
  ledger:    [[0, 1.05, 900, 520], [1, 1, 960, 540]],
  window:    [[0, 1, 960, 540], [1, 1.06, 820, 470]],
  chorus1:   [[0, 1.06, 960, 500], [0.5, 1, 960, 540], [1, 1.06, 1060, 500]],
  neighbour: [[0, 1, 960, 540], [1, 1.05, 1000, 500]],
  patience:  [[0, 1.06, 880, 520], [1, 1, 960, 540]],
  window2:   [[0, 1.06, 820, 470], [1, 1, 960, 540]],
  chorus2:   [[0, 1, 960, 540], [0.5, 1.07, 880, 480], [1, 1.03, 1010, 520]],
  break:     [[0, 1, 960, 540], [1, 1.06, 980, 480]],
  bridge:    [[0, 1, 960, 540], [0.5, 1.06, 880, 500], [1, 1.04, 1000, 480]],
  door:      [[0, 1, 960, 500], [1, 1.1, 960, 430]],
  bloom:     [[0, 1.08, 960, 460], [0.35, 1, 960, 540], [0.7, 1.06, 900, 500], [1, 1.03, 1010, 520]],
  seeds:     [[0, 1, 960, 540], [1, 1.1, 960, 520]],
  end:       [[0, 1.04, 960, 520], [1, 1, 960, 540]],
};
const CAM916 = {
  dawn:      [[0, 1, 760, 540], [0.55, 1.05, 1300, 500], [1, 1.02, 1250, 520]],
  envelopes: [[0, 1, 900, 540], [1, 1.08, 960, 540]],
  ledger:    [[0, 1, 600, 540], [1, 1.02, 1420, 540]],
  window:    [[0, 1, 480, 540], [1, 1.06, 520, 500]],
  chorus1:   [[0, 1, 1440, 540], [0.5, 1, 960, 540], [1, 1, 620, 540]],
  neighbour: [[0, 1, 480, 540], [1, 1, 1400, 540]],
  patience:  [[0, 1, 470, 540], [1, 1, 1440, 540]],
  window2:   [[0, 1.06, 520, 500], [1, 1, 720, 540]],
  chorus2:   [[0, 1, 620, 540], [0.5, 1.04, 1000, 520], [1, 1, 1440, 540]],
  break:     [[0, 1, 760, 540], [1, 1.04, 1180, 520]],
  bridge:    [[0, 1, 700, 540], [0.5, 1.04, 720, 520], [1, 1.02, 1300, 480]],
  door:      [[0, 1, 960, 540], [1, 1.12, 960, 460]],
  bloom:     [[0, 1.06, 960, 500], [0.35, 1, 960, 540], [0.7, 1, 600, 540], [1, 1, 1300, 540]],
  seeds:     [[0, 1, 960, 540], [1, 1.12, 960, 540]],
  end:       [[0, 1.04, 960, 520], [1, 1, 960, 540]],
};
const ss = (u) => u * u * (3 - 2 * u);
function camFor(e, t) {
  const [key, t0, t1] = ERAS[e];
  const K = (TALL ? CAM916 : CAM16)[key] || [[0, 1, 960, 540]];
  const u = clamp((t - t0) / (t1 - t0));
  let a = K[0], b = K[K.length - 1];
  for (let i = 0; i < K.length - 1; i++) if (u >= K[i][0] && u <= K[i + 1][0]) { a = K[i]; b = K[i + 1]; break; }
  const k = b[0] > a[0] ? ss(clamp((u - a[0]) / (b[0] - a[0]))) : 0;
  let z = lerp(a[1], b[1], k), cx = lerp(a[2], b[2], k), cy = lerp(a[3], b[3], k);
  // keep the frame inside the drawn world (x -30..1950, y -30..1110 in 16:9; the 9:16 bands cover y beyond)
  const zo = z * (TALL ? TALL_Z : 1), hw = OW / 2 / zo, hh = OH / 2 / zo;
  cx = clamp(cx, hw - 30, W + 30 - hw);
  if (!TALL) cy = clamp(cy, hh - 30, H + 30 - hh);
  const sy = TALL ? TALL_CY : OH / 2;
  return { z: zo, tx: OW / 2 - zo * cx, ty: sy - zo * cy };
}

// ---- 9:16 extension bands, drawn under each scene in world coordinates (the scene paints over its own 0..1080)
const TOP_TINT = { dawn: '#4d6178', envelopes: '#c9b48e', ledger: '#c9b48e', window: '#8fa2b3', chorus1: '#f2d38e', neighbour: '#e9cf8e', patience: '#f2d38e', window2: '#8fa2b3', chorus2: '#f2d38e', break: '#f8dc96', door: '#f4cf7c', bloom: '#fbe3a1', seeds: '#fbe2a0', end: '#fbe3a1' };
const SHELF = { envelopes: '#3e281c', ledger: '#3e281c', patience: '#3e281c', seeds: '#3e281c' };
const GROWN = { chorus1: 1, neighbour: 1, patience: 1, chorus2: 2, break: 2, bloom: 3, seeds: 3, end: 3 };
function tallBands(key) {
  const top = -360, bot = 1560;
  if (key === 'bridge') {
    cut(rect(-60, top, W + 120, 400, 0), '#8a6446', { key: 'xTopB', tear: 0, shadow: false, shade: false, pat: pat.stripes('rgba(40,22,10,0.35)', 4, 96, Math.PI / 2) });
    cut(rect(1080, -60, 640, 140, 0), GH.frame, { key: 'xWinB', shadow: false, tear: 0 });   // the window frame rises past the top
  } else {
    // the upper roof: iron frame with a row of slanted panes, tinted like the scene's glass
    cut(rect(-60, top, W + 120, 420, 0), GH.frame, { key: 'xTop', tear: 0, shadow: false, shade: false });
    const c = TOP_TINT[key] || '#c9b48e';
    for (let i = 0; i < 7; i++) cut([[-40 + i * 300, -340], [230 + i * 300, -340], [250 + i * 300, -60], [-20 + i * 300, -60]], c, { key: 'xPane' + i, shadow: false, tear: 0.3, pat: pat.stripes('rgba(255,250,225,0.28)', 6, 70, 0.5) });
    for (let i = 0; i < 8; i++) dot(-45 + i * 300, -350, 5, '#151b1e');
    // hanging baskets that fill out as the song grows (none before the first chorus)
    const n = GROWN[key] || 0;
    for (let i = 0; i < n; i++) hangingBasket([520, 1420, 960][i], -40, 0.9, 'xHb' + i);
  }
  // the shelf below: the same dark wood as the bench's underside, two planks catching a little light
  const sc = SHELF[key] || '#4a3022';
  cut(rect(-60, 1060, W + 120, bot - 1060, 0), sc, { key: 'xBot', tear: 0, shadow: false, shade: false, pat: pat.grainWood('rgba(20,10,5,0.25)') });
  cut(rect(-60, 1250, W + 120, 16, 2), '#5a3a28', { key: 'xPl1', shadow: false, tear: 0 });
  cut(rect(-60, 1420, W + 120, 16, 2), '#5a3a28', { key: 'xPl2', shadow: false, tear: 0 });
}
function hangingBasket(x, y, s, key) {
  ink([[x, y - 400], [x, y - 40 * s]], { w: 3, color: '#151b1e', key: key + 'h' });
  for (let k = 0; k < 7; k++) { const a = Math.PI / 2 + (k - 3) * 0.32, L = 70 * s; cut(rot(ellipsePts(x + Math.cos(a) * L * 0.8, y + Math.sin(a) * L * 0.8, L * 0.9, 15 * s, 0, 14), x + Math.cos(a) * L * 0.8, y + Math.sin(a) * L * 0.8, a), k % 2 ? PAL.green : PAL.greenD, { key: key + 'l' + k, sb: 5 }); }
  cut(ellipsePts(x, y - 30 * s, 54 * s, 34 * s, 0, 20), '#b5653b', { key: key + 'p', sb: 6 });
}

// ---- one setup into a layer, with its camera
const PL = [];
function player(i) { if (!PL[i]) { const c = document.createElement('canvas'); c.width = OW; c.height = OH; PL[i] = c; } return PL[i]; }
function drawSetup(e, target, t) {
  const saved = ctx; ctx = target.getContext('2d');
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1; ctx.filter = 'none'; ctx.setLineDash([]);
  ctx.fillStyle = STYLE.paper; ctx.fillRect(0, 0, OW, OH);
  const keepT = TT; E0 = ERA_LIST[e][0]; if (TT < E0) TT = E0;
  const cam = camFor(e, t); ctx.setTransform(cam.z, 0, 0, cam.z, cam.tx, cam.ty);
  if (TALL) tallBands(ERAS[e][0]);
  DEFER = []; ERA_LIST[e][2](); DEFER = null;
  TT = keepT;
  ctx.restore(); ctx = saved;
}
function grainOut(n) {
  const R = RNG('grainP', B);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.fillStyle = 'rgba(70,45,25,0.13)'; ctx.beginPath(); for (let i = 0; i < n; i++) ctx.rect(R.r(0, OW), R.r(0, OH), 1.7, 1.7); ctx.fill();
  ctx.fillStyle = 'rgba(255,250,236,0.20)'; ctx.beginPath(); for (let i = 0; i < n; i++) ctx.rect(R.r(0, OW), R.r(0, OH), 1.9, 1.9); ctx.fill();
}
const setupAt = (t) => { for (let i = ERA_LIST.length - 1; i >= 0; i--) if (t >= ERA_LIST[i][0] - 1e-6) return i; return 0; };
function renderPlate(t, canvas) {
  const cv = canvas || document.getElementById('c');
  ctx = cv.getContext('2d');
  F = ((Math.round(t * FPS) % NFRAMES) + NFRAMES) % NFRAMES;
  B = Math.floor(F / 2);
  TT = (B * 2) / FPS;          // the paper boils on twos, as the cut-paper style does
  const tf = F / FPS;           // the camera and the dissolves move on every frame
  const e = setupAt(tf);
  // a dissolve straddles each setup boundary: XF/2 either side of it
  const next = e + 1 < ERA_LIST.length ? ERA_LIST[e + 1][0] : Infinity, prevB = ERA_LIST[e][0];
  let a = e, b = -1, u = 0;
  if (tf >= next - XF / 2) { b = e + 1; u = (tf - (next - XF / 2)) / XF; }
  else if (e > 0 && tf < prevB + XF / 2) { a = e - 1; b = e; u = (tf - (prevB - XF / 2)) / XF; }
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
  drawSetup(a, player(0), tf); ctx.drawImage(player(0), 0, 0);
  if (b >= 0) { drawSetup(b, player(1), tf); ctx.globalAlpha = ss(clamp(u)); ctx.drawImage(player(1), 0, 0); ctx.globalAlpha = 1; }
  grainOut(TALL ? 3600 : 3000);
  ctx.restore();
  return TIMELINE.shots[b >= 0 && u >= 0.5 ? b : a].id;
}
window.renderFrame = renderPlate;
