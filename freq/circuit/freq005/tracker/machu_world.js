// ================= FREQ 005 · I PRIORITIZE MYSELF · MACHU PICCHU (one world, many modes) =================
// One continuous mountain world: the citadel saddle at the origin, terraces on its east flank, Huayna Picchu to the
// north, Machu Picchu Mountain to the south, the Sun Gate (Inti Punku) on the south-east ridge, the Urubamba gorge
// 350 m below with a cloud sea filling it. Modes pick where he is and what time of day it is.
const MODE = P.get('mode') || 'film';
const MAP = await (await fetch(P.get('env') || './env_song.json')).json();
const noOutline = (m) => { m.userData.outlineParameters = { visible: false }; return m; };
const V3 = (x, y, z) => new THREE.Vector3(x, y, z);
const clamp = (x, a, b) => Math.max(a, Math.min(b, x)), clamp01 = (x) => clamp(x, 0, 1), lerp = (a, b, k) => a + (b - a) * k;
const sstep = (a, b, x) => { const t = clamp01((x - a) / (b - a)); return t * t * (3 - 2 * t); };
const [gWalk, gRun, gSprint, gStairs, gIdle, gBoxIdle] = await Promise.all(['walk', 'run', 'sprint', 'stairs', 'idle', 'box_idle'].map(LD));
const S = new THREE.Scene();
const NOISE = `float h2(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); }
  float vn(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y); }
  float fbm(vec2 p){ float a=.5, s=0.; for(int i=0;i<5;i++){ s+=a*vn(p); p*=2.03; a*=.5; } return s; }`;
// value noise in JS (terrain)
const hj = (x, y) => { const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return s - Math.floor(s); };
const vnj = (x, y) => { const ix = Math.floor(x), iy = Math.floor(y); let fx = x - ix, fy = y - iy; fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy);
  return lerp(lerp(hj(ix, iy), hj(ix + 1, iy), fx), lerp(hj(ix, iy + 1), hj(ix + 1, iy + 1), fx), fy); };
const fbmj = (x, y, o = 5) => { let a = 0.5, s = 0; for (let i = 0; i < o; i++) { s += a * vnj(x, y); x *= 2.03; y *= 2.03; a *= 0.5; } return s; };

// ---------------- the land ----------------
const HUAYNA = V3(0, 0, -250), MPM = V3(30, 0, 360), GATE = V3(175, 0, 135), FLOOR = -350;
const TERR = { x0: 46, step: 4.6, rise: 2.6, n: 12, z0: -70, z1: 60 };   // terraces down the east flank: 12 treads
const segDist = (x, z, a, b) => { const dx = b.x - a.x, dz = b.z - a.z, L2 = dx * dx + dz * dz; let t = ((x - a.x) * dx + (z - a.z) * dz) / L2; t = clamp01(t);
  const px = a.x + dx * t, pz = a.z + dz * t; return [Math.hypot(x - px, z - pz), t]; };
const RIDGE = [[HUAYNA, V3(0, 0, -60), 120, 20], [V3(0, 0, -60), V3(0, 0, 80), 20, 10], [V3(0, 0, 80), MPM, 10, 380], [MPM, GATE, 380, 98]];
function H0(x, z) {
  // the ridge line (crest height along it), falling away to the gorge on both sides
  let y = FLOOR;
  for (const [a, b, ha, hb] of RIDGE) { const [d, t] = segDist(x, z, a, b); const crest = lerp(ha, hb, t); y = Math.max(y, FLOOR + (crest - FLOOR) * Math.exp(-Math.pow(d / 95, 1.35))); }
  // Huayna Picchu: the sugarloaf horn
  { const d = Math.hypot(x - HUAYNA.x, z - HUAYNA.z); y = Math.max(y, 195 * Math.exp(-Math.pow(d / 130, 1.5)) + FLOOR * (1 - Math.exp(-Math.pow(d / 190, 2)))); }
  // Machu Picchu Mountain: the broad mass to the south
  { const d = Math.hypot(x - MPM.x, z - MPM.z); y = Math.max(y, -60 + 520 * Math.exp(-Math.pow(d / 170, 1.4))); }
  // far gorge walls (the Urubamba loops round the whole ridge)
  { const r = Math.hypot(x * 0.8, z * 0.55); y = Math.max(y, FLOOR + 900 * sstep(820, 1500, r)); }
  // rock and forest texture in the shape
  { const calm = 0.2 + 0.8 * sstep(90, 200, Math.hypot(x - HUAYNA.x, z - HUAYNA.z));   // Huayna Picchu's flanks are smoother so its stair can follow them
    y += ((fbmj(x * 0.012, z * 0.012) - 0.5) * 70 * sstep(-300, 60, y) + (fbmj(x * 0.05 + 7, z * 0.05) - 0.5) * 10) * calm; }
  // the Sun Gate: a pass on the ridge (level shelf, the trail falling away from it to the citadel)
  { const GY0 = 92, gd = Math.hypot(x - GATE.x, z - GATE.z); const [d, t] = segDist(x, z, GATE, V3(46, 0, 64));
    const trailY = lerp(GY0, 0, Math.pow(t, 1.15)); y = lerp(y, trailY, sstep(26, 8, d) * sstep(-0.01, 0.06, t) ) ;
    const [d2] = segDist(x, z, V3(GATE.x * 1.18, 0, GATE.z * 1.18), GATE); y = lerp(y, GY0, sstep(22, 6, Math.min(gd, d2))); }
  // the citadel saddle: a level shelf
  const sd = Math.hypot(x * 1.0, z * 0.75); y = lerp(y, 0, sstep(95, 66, sd));   // the whole citadel (houses, doorways, the Intihuatana mound) stands on one level shelf
  return y;
}
// terraces: level treads stepping down the east flank (and a few down the west)
function terraceY(x, z) {
  if (z < TERR.z0 || z > TERR.z1 || x < TERR.x0) return null; const i = Math.floor((x - TERR.x0) / TERR.step) + 1; if (i > TERR.n) return null; return -TERR.rise * i; }
const CARVE = new Map();   // 2 m grid -> list of route points [x, y, z]
function carveRoute(pts) { for (let i = 1; i < pts.length; i++) { const [a, b] = [pts[i - 1], pts[i]], L = Math.hypot(b[0] - a[0], b[2] - a[2]); for (let s = 0; s <= L; s += 0.5) { const k = s / L, p = [lerp(a[0], b[0], k), lerp(a[1], b[1], k), lerp(a[2], b[2], k)];
      const key = Math.round(p[0] / 2) + ',' + Math.round(p[2] / 2); if (!CARVE.has(key)) CARVE.set(key, []); CARVE.get(key).push(p); } } }
let CAP = null;   // Huayna Picchu's top is levelled to its stair's last landing (set once the stair is laid)
function carved(x, z, y) {
  if (CAP) { const d = Math.hypot(x - CAP.x, z - CAP.z); if (d < 34) y = lerp(Math.min(y, CAP.y + 0.04 * d * d / 10), y, sstep(14, 34, d)); }
  let best = 1e9, by = 0; const gx = Math.round(x / 2), gz = Math.round(z / 2);
  for (let i = -8; i <= 8; i++) for (let j = -8; j <= 8; j++) { const L = CARVE.get((gx + i) + ',' + (gz + j)); if (!L) continue; for (const p of L) { const d = Math.hypot(x - p[0], z - p[2]); if (d < best) { best = d; by = p[1]; } } }
  // the cut or fill beside the path slopes back at about 1 : 1.3, so a deep cut opens wide instead of a slot
  if (best > 17) return y; const dep = Math.abs(y - (by - 0.3)), R = Math.max(y > by ? 6 : 3.5, 1.4 + 1.3 * dep);
  return best > R ? y : lerp(by - 0.3, y, sstep(1.4, R, best)); }
const CLR = new Map(); function clearPath(xz) { for (let i = 1; i < xz.length; i++) { const [a, b] = [xz[i - 1], xz[i]], L = Math.hypot(b[0] - a[0], b[1] - a[1]); for (let s = 0; s <= L; s += 1) { const x = lerp(a[0], b[0], s / L), z = lerp(a[1], b[1], s / L), k = Math.round(x / 2) + ',' + Math.round(z / 2); if (!CLR.has(k)) CLR.set(k, []); CLR.get(k).push([x, 0, z]); } } }
const nearClear = (x, z, r) => { const gx = Math.round(x / 2), gz = Math.round(z / 2), n = Math.ceil(r / 2) + 1; for (let i = -n; i <= n; i++) for (let j = -n; j <= n; j++) { const L = CLR.get((gx + i) + ',' + (gz + j)); if (L) for (const p of L) if (Math.hypot(x - p[0], z - p[2]) < r) return true; } return false; };
const nearRoute = (x, z, r) => { const gx = Math.round(x / 2), gz = Math.round(z / 2), n = Math.ceil(r / 2) + 1; for (let i = -n; i <= n; i++) for (let j = -n; j <= n; j++) { const L = CARVE.get((gx + i) + ',' + (gz + j)); if (L) for (const p of L) if (Math.hypot(x - p[0], z - p[2]) < r) return true; } return false; };
function surfY(x, z) { const t = terraceY(x, z); return t !== null ? t : carved(x, z, H0(x, z)); }
// what the terrain mesh shows: under the terraces it drops below the treads (the treads are their own meshes)
function meshY(x, z) { const t = terraceY(x, z); return t !== null ? Math.min(t - 2.5, H0(x, z)) : carved(x, z, H0(x, z)); }

// the steep routes are laid on the raw mountain first and cut into it as ledges
const HUAYNA_XZ = (() => { const pts = []; const turns = 7; for (let i = 0; i <= 140; i += 2) { const k = i / 140; const ang = Math.PI * 0.75 + Math.sin(k * Math.PI * turns) * 0.42;
    const r = lerp(170, 8, Math.pow(k, 0.9)); pts.push([HUAYNA.x + Math.sin(ang) * r * 0.9, HUAYNA.z + Math.cos(ang) * r * -1]); } return pts; })();
const RIVER_XZ = (() => { const pts = []; for (let i = 0; i <= 60; i++) { const k = i / 60; pts.push([300 - 110 * k + Math.sin(k * 14) * 5, 60 + 40 * k + Math.cos(k * 11) * 6]); } return pts; })();
// ---------------- stairs built from his feet ----------------
// David's stair clip plants a foot every half cycle, 0.218 m up and 0.24 m on (measured from the clip: right toe at
// phase 0, left at 0.5, root climbing 0.436 / 0.479 per cycle). So every flight here is built at exactly that rise and
// run, and he starts each flight at phase 0 on its bottom tread: each tread sits under a planted foot. Between flights
// he walks level landings. Riser k stands 0.04 m past his heel line so the heel lands on the tread, toes just short.
const RISE = 0.218, RUN = 0.24, FSL = RISE / RUN, R_OFF = 0.04;
class StairPath {
  // xz: polyline; want(s): target height of the ground along it (the path climbs as needed to follow it)
  // opts.flights: explicit [{ s0, n }] instead of the automatic layout; opts.y0 starting level
  constructor(xz, want, opts = {}) {
    const P = []; let acc = 0;
    for (let i = 0; i < xz.length; i++) { if (i) acc += Math.hypot(xz[i][0] - xz[i - 1][0], xz[i][1] - xz[i - 1][1]); P.push([xz[i][0], xz[i][1], acc]); }
    this.P = P; this.L = acc; const segs = []; let y = opts.y0 ?? want(0), s = 0, ls = 0;
    if (opts.flights) { for (const f of opts.flights) { segs.push({ t: 'land', s0: ls, s1: f.s0, y0: y }); segs.push({ t: 'flight', s0: f.s0, s1: f.s0 + RUN * f.n, y0: y, n: f.n }); y += RISE * f.n; ls = f.s0 + RUN * f.n; } }
    else while (s < this.L - 1.5) {
      if (want(s + 0.7) - y > RISE * 1.6) { if (s - ls < 0.9 && segs.length) { s += 0.1; continue; }   // landings at least 0.9 m
        let n = 0; while (s + RUN * (n + 1) < this.L - 1.2 && n < 64 && want(s + RUN * (n + 1)) - (y + RISE * n) > -0.12) n++; n = Math.max(n, 3);
        segs.push({ t: 'land', s0: ls, s1: s, y0: y }); segs.push({ t: 'flight', s0: s, s1: s + RUN * n, y0: y, n }); y += RISE * n; s += RUN * n; ls = s; }
      else s += 0.1; }
    segs.push({ t: 'land', s0: ls, s1: this.L, y0: y }); this.segs = segs.filter((g) => g.s1 - g.s0 > 1e-4);
    // time map: walk the landings at the walk clip's own pace, climb the flights at the stair clip's
    let t = 0; for (const g of this.segs) { g.t0 = t; t += (g.s1 - g.s0) / (g.t === 'flight' ? 0.48 / 0.6 : 1.62 / 1.233); g.t1 = t; } this.T = t;
  }
  seg(s) { for (const g of this.segs) if (s <= g.s1) return g; return this.segs[this.segs.length - 1]; }
  y(s) { const g = this.seg(s); return g.t === 'flight' ? g.y0 + FSL * clamp(s - g.s0, 0, RUN * g.n) : g.y0; }
  // the stone surface under s (stepped on flights)
  top(s) { const g = this.seg(s); if (g.t !== 'flight') return g.y0; const k = Math.floor((s - g.s0 - R_OFF) / RUN); return g.y0 + RISE * clamp(k, 0, g.n); }
  xz(s) { s = clamp(s, 0, this.L); const P = this.P; let lo = 0, hi = P.length - 1; while (hi - lo > 1) { const m = (lo + hi) >> 1; if (P[m][2] <= s) lo = m; else hi = m; }
    const a = P[lo], b = P[hi], k = (s - a[2]) / Math.max(1e-6, b[2] - a[2]); return [lerp(a[0], b[0], k), lerp(a[1], b[1], k)]; }
  at(s) { const [x, z] = this.xz(s); return V3(x, this.y(s), z); }
  heading(s) { const a = this.xz(s - 0.4), b = this.xz(s + 0.4); return Math.atan2(b[0] - a[0], b[1] - a[1]); }
  sAt(t) { t = clamp(t, 0, this.T); for (const g of this.segs) if (t <= g.t1) return g.s0 + (g.s1 - g.s0) * (t - g.t0) / Math.max(1e-6, g.t1 - g.t0); return this.L; }
  tAt(s) { const g = this.seg(s); return g.t0 + (g.t1 - g.t0) * (s - g.s0) / Math.max(1e-6, g.s1 - g.s0); }
  // the ground under the path is cut to just below its stone so the treads and paving stand on it
  carve() { const pts = []; for (let s = 0; s <= this.L; s += 0.5) { const [x, z] = this.xz(s); const g = this.seg(s); pts.push([x, (g.t === 'flight' ? this.y(s) - 0.62 : g.y0 - 0.45) + 0.3, z]); } carveRoute(pts); }   // deep enough that the ground's coarse triangles never poke up between the treads
}
const densify = (xz, step = 0.5) => { const o = [xz[0]]; for (let i = 1; i < xz.length; i++) { const [a, b] = [xz[i - 1], xz[i]], L = Math.hypot(b[0] - a[0], b[1] - a[1]), n = Math.max(1, Math.ceil(L / step)); for (let j = 1; j <= n; j++) o.push([lerp(a[0], b[0], j / n), lerp(a[1], b[1], j / n)]); } return o; };
const profileOf = (xz) => { const d = densify(xz), ys = d.map(([x, z]) => H0(x, z)); for (let it = 0; it < 6; it++) for (let i = 1; i < ys.length - 1; i++) ys[i] = (ys[i - 1] + 2 * ys[i] + ys[i + 1]) / 4;
  const acc = [0]; for (let i = 1; i < d.length; i++) acc.push(acc[i - 1] + Math.hypot(d[i][0] - d[i - 1][0], d[i][1] - d[i - 1][1]));
  return { xz: d, want: (s) => { let i = 0; while (i < acc.length - 1 && acc[i + 1] < s) i++; return ys[Math.min(i, ys.length - 1)]; } }; };
const HP = profileOf(HUAYNA_XZ), RP = profileOf(RIVER_XZ);
const P_HUAYNA = new StairPath(HP.xz, HP.want), P_RIVER = new StairPath(RP.xz, RP.want);
// the Intihuatana mound: four rings 7 risers high; a flight against the south face of each ring, landings on the platforms
const INTI = V3(-36, 0, -44), RING_H = 7 * RISE, INTI_TOP = 4 * RING_H, RING_R = (k) => 11 - k * 2.4;
const P_INTI = new StairPath([[INTI.x, INTI.z + 15], [INTI.x, INTI.z + 1.4]], () => 0,
  { y0: 0, flights: [0, 1, 2, 3].map((k) => ({ s0: (15 - (RING_R(k) + 0.5)) - (R_OFF + RUN * 7), n: 7 })) });
P_HUAYNA.carve(); P_RIVER.carve(); { const e = P_HUAYNA.at(P_HUAYNA.L); CAP = { x: e.x, z: e.z, y: e.y - 0.3 }; }
// the gate trail is cut level across its slope too (built before the visible ground, so what he walks on is what is drawn)
class Route { constructor(pts) { this.c = new THREE.CatmullRomCurve3(pts.map((p) => V3(p[0], p[1], p[2])), false, 'centripetal', 0.5); this.L = this.c.getLength(); }
  at(s) { return this.c.getPointAt(clamp01(s / this.L)); } heading(s) { const d = this.at(s + 0.6).sub(this.at(s - 0.6)); return Math.atan2(d.x, d.z); } }
const groundRoute = (xz, lift = 0) => { const pts = []; for (let i = 1; i < xz.length; i++) { const [a, b] = [xz[i - 1], xz[i]], L = Math.hypot(b[0] - a[0], b[1] - a[1]), n = Math.max(1, Math.ceil(L / 1.5));
    for (let j = i === 1 ? 0 : 1; j <= n; j++) { const x = lerp(a[0], b[0], j / n), z = lerp(a[1], b[1], j / n); pts.push([x, surfY(x, z) + lift, z]); } } return new Route(pts); };
const GATE_TRAIL_XZ = [[GATE.x - 4, GATE.z - 3], [150, 114], [124, 98], [98, 84], [72, 74], [46, 64]];
const GATE_TRAIL_PTS = (() => { const g = groundRoute(GATE_TRAIL_XZ, 0); const pts = []; for (let d = 0; d <= g.L; d += 1) { const p = g.at(d); pts.push([p.x, H0(p.x, p.z), p.z]); }
  for (let it = 0; it < 4; it++) for (let i = 1; i < pts.length - 1; i++) pts[i][1] = (pts[i - 1][1] + pts[i][1] * 2 + pts[i + 1][1]) / 4; return pts; })();
carveRoute(GATE_TRAIL_PTS);

// terrain: a coarse far sheet and a fine near sheet (citadel, terraces, Huayna Picchu, the gate ridge), coloured by slope
function terrainMesh(cx, cz, sx, sz, nx, nz, sink = 0) {
  const g = new THREE.PlaneGeometry(sx, sz, nx, nz); g.rotateX(-Math.PI / 2); g.translate(cx, 0, cz);
  const p = g.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i); p.setY(i, meshY(x, z) - sink); } g.computeVertexNormals();
  const n = g.attributes.normal, col = new Float32Array(p.count * 3), c = new THREE.Color();
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i), ny = n.getY(i), v = fbmj(x * 0.08, z * 0.08), v2 = fbmj(x * 0.02 + 3, z * 0.02);
    const grass = [0.26 + 0.07 * v, 0.44 + 0.1 * v, 0.15], forest = [0.1 + 0.04 * v2, 0.22 + 0.07 * v, 0.11 + 0.03 * v], rockc = [0.24 + 0.08 * v, 0.27 + 0.08 * v, 0.27 + 0.07 * v];
    const a = sstep(0.8, 0.93, ny), b = sstep(0.22, 0.4, ny + 0.25 * (v2 - 0.5));
    for (let k = 0; k < 3; k++) col[i * 3 + k] = lerp(lerp(rockc[k], forest[k], b), grass[k], a) * (y < -300 ? 0.7 : 1); }
  g.setAttribute('color', new THREE.BufferAttribute(col, 3)); return g; }
const terrMat = toon(0xffffff, { vertexColors: true }); terrMat.userData.outlineParameters = { visible: false };
terrMat.onBeforeCompile = (sh) => {   // world-space grain: rock strata, forest clumps, grass tufts
  sh.vertexShader = 'varying vec3 vWP;\n' + sh.vertexShader.replace('#include <worldpos_vertex>', '#include <worldpos_vertex>\n vWP = (modelMatrix * vec4(transformed, 1.)).xyz;');
  sh.fragmentShader = 'varying vec3 vWP;\n' + NOISE + '\n' + sh.fragmentShader.replace('#include <color_fragment>', `#include <color_fragment>
    { vec3 nw = normalize(cross(dFdx(vWP), dFdy(vWP))); float up = abs(nw.y);
      float n1 = fbm(vWP.xz * .35) , n2 = fbm(vec2(vWP.x + vWP.z, vWP.y) * vec2(.05, .35) + fbm(vWP.xz * .03) * 3.);   // tufts on the level, strata on the faces
      float g = mix(.75 + .5 * n2, .8 + .4 * n1, smoothstep(.55, .85, up));
      float fine = fbm(vWP.xz * 2.2 + vWP.y) * .3 + .85; diffuseColor.rgb *= g * fine; }`); };
terrMat.extensions = { derivatives: true };
{ const m = new THREE.Mesh(terrainMesh(0, 0, 2800, 2800, 360, 360, 2.0), terrMat); m.userData.ground = true; S.add(m); }
{ const m = new THREE.Mesh(terrainMesh(50, -80, 560, 760, 430, 580), terrMat); m.userData.ground = true; S.add(m); }
// terrace treads: level grass with a stone kerb, one per terrace
for (let i = 1; i <= TERR.n; i++) { const x0 = TERR.x0 + TERR.step * (i - 1), y = -TERR.rise * i;
  const tr = new THREE.Mesh(new THREE.BoxGeometry(TERR.step, 2.5, TERR.z1 - TERR.z0 - 8), terrMat); tr.position.set(x0 + TERR.step / 2, y - 1.25, (TERR.z0 + TERR.z1) / 2);
  const cg = tr.geometry; const cc = new Float32Array(cg.attributes.position.count * 3); for (let k = 0; k < cc.length; k += 3) { const r = 0.85 + 0.3 * Math.random(); cc[k] = 0.27 * r; cc[k + 1] = 0.45 * r; cc[k + 2] = 0.16 * r; } cg.setAttribute('color', new THREE.BufferAttribute(cc, 3)); tr.userData.ground = true; S.add(tr); }

clearPath(GATE_TRAIL_XZ); { const g = Math.atan2(-GATE.x, -GATE.z), fx = Math.sin(g), fz = Math.cos(g); clearPath([[GATE.x - fx * 30, GATE.z - fz * 30], [GATE.x + fx * 8, GATE.z + fz * 8]]); }
// a tree crown: a cauliflower of lumps, not a ball
const CROWN = (() => { const parts = []; const L = [[0, 0.15, 0, 0.72], [0.45, 0.0, 0.1, 0.55], [-0.4, 0.02, 0.2, 0.5], [0.05, 0.05, -0.45, 0.52], [0.1, 0.55, 0.05, 0.45], [-0.2, 0.35, -0.25, 0.4]];
  for (const [x, y, z, r] of L) { const g = new THREE.IcosahedronGeometry(r, 1); const p = g.attributes.position; for (let i = 0; i < p.count; i++) { const k = 1 + 0.12 * Math.sin(p.getX(i) * 9 + p.getY(i) * 7) * Math.cos(p.getZ(i) * 8); p.setXYZ(i, p.getX(i) * k + x, Math.max(-0.25, p.getY(i) * k + y), p.getZ(i) * k + z); } parts.push(g.toNonIndexed()); }
  const g = BufferGeometryUtils.mergeGeometries(parts); g.computeVertexNormals(); return g; })();
// cloud forest: crowns on the slopes (not on the level or the cliffs): rounded, layered, deep greens with lit tops
{ const N = 30000, geo = CROWN, im = new THREE.InstancedMesh(geo, toon(0xffffff), N); im.material.userData.outlineParameters = { thickness: 0.0012 };
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), col = new THREE.Color(); let n = 0, tries = 0;
  while (n < N && tries < N * 8) { tries++; const near = rnd() < 0.55; const x = near ? 40 + (rnd() - 0.5) * 520 : (rnd() - 0.5) * 1900, z = near ? -80 + (rnd() - 0.5) * 760 : (rnd() - 0.5) * 1900, y = surfY(x, z);
    if (y < FLOOR + 8 || y > 290) continue; if (nearRoute(x, z, 5) || nearClear(x, z, 6)) continue; if (Math.hypot(x, z * 0.75) < 82) continue; if (terraceY(x, z) !== null) continue; if (Math.hypot(x - GATE.x, z - GATE.z) < 14) continue;
    const e = 2.2, dx = surfY(x + e, z) - surfY(x - e, z), dz = surfY(x, z + e) - surfY(x, z - e), sl = Math.hypot(dx, dz) / (2 * e);
    if (sl < 0.22 || sl > 3.2) continue;
    const s = (near ? 1.6 : 2.6) + rnd() * 2.6; q.setFromEuler(new THREE.Euler(rnd() * 0.4, rnd() * 6, rnd() * 0.4)); m4.compose(V3(x, y + s * 0.35, z), q, V3(s, s * (0.65 + rnd() * 0.35), s)); im.setMatrixAt(n, m4);
    const v = 0.65 + rnd() * 0.55, hue = rnd(); col.setRGB((0.1 + 0.08 * hue) * v, (0.26 + 0.12 * rnd()) * v, (0.1 + 0.04 * hue) * v); im.setColorAt(n, col); n++; }
  im.count = n; im.instanceColor.needsUpdate = true; S.add(im); }

// ---------------- granite: mortarless blocks ----------------
const granTex = (() => { const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d'); g.fillStyle = '#b9b6ad'; g.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 2600; i++) { const v = 150 + Math.random() * 70; g.fillStyle = `rgba(${v},${v - 4},${v - 12},.35)`; g.fillRect(Math.random() * 256, Math.random() * 256, 1 + Math.random() * 3, 1 + Math.random() * 3); }
  for (let i = 0; i < 40; i++) { g.fillStyle = `rgba(70,80,60,${0.06 + Math.random() * 0.1})`; g.beginPath(); g.arc(Math.random() * 256, Math.random() * 256, 4 + Math.random() * 18, 0, 6.3); g.fill(); }   // lichen
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; return t; })();
const BLOCKS = [];   // [x, y, z, w, h, d, rotY, tint]
function block(x, y, z, w, h, d, r = 0, tint = 0.82 + rnd() * 0.3) { BLOCKS.push([x, y, z, w, h, d, r, tint]); }
// a wall from a to b (ground level y0), height hgt, thickness th: courses of blocks with staggered joints; opening = [t0, t1, top] along the wall
function wall(ax, az, bx, bz, y0, hgt, th = 0.9, open = null, yFn = null) {
  const L = Math.hypot(bx - ax, bz - az), r = Math.atan2(bx - ax, bz - az) - Math.PI / 2, ux = (bx - ax) / L, uz = (bz - az) / L;
  let y = 0; let row = 0;
  while (y < hgt - 0.05) { const ch = Math.min(hgt - y, 0.42 + rnd() * 0.3); let s = row % 2 ? -0.3 * rnd() : 0;
    while (s < L) { const w = Math.min(L - s, 0.6 + rnd() * 0.9); const mid = s + w / 2;
      const inOpen = open && mid > open[0] && mid < open[1] && y < open[2] - 0.05;
      if (!inOpen && w > 0.12) { const yb = yFn ? yFn(ax + ux * mid, az + uz * mid) : y0; block(ax + ux * mid, yb + y + ch / 2, az + uz * mid, w - 0.035, ch - 0.03, th, r); }
      s += w; }
    y += ch; row++; }
}
// a trapezoid doorway in a wall: jambs that lean in, a single long lintel
function doorway(cx, cz, rotY, y0, opts = {}) {
  const ow0 = opts.w0 || 1.3, ow1 = opts.w1 || 0.95, oh = opts.h || 2.5, W2 = opts.wall || 4.4, wallH = opts.hh || 3.6, th = opts.th || 1.0;
  const ux = Math.cos(rotY), uz = -Math.sin(rotY);
  let y = 0, row = 0;
  while (y < wallH - 0.05) { const ch = Math.min(wallH - y, 0.4 + rnd() * 0.22); const halfOpen = y < oh ? lerp(ow0, ow1, (y + ch / 2) / oh) / 2 : 0;
    // left and right of the opening
    for (const side of [-1, 1]) { let s = halfOpen; while (s < W2 / 2) { const w = Math.min(W2 / 2 - s, 0.5 + rnd() * 0.7); const m = side * (s + w / 2);
        block(cx + ux * m, y0 + y + ch / 2, cz + uz * m, w - 0.03, ch - 0.03, th, rotY); s += w; } }
    if (y < oh && y + ch >= oh) { block(cx, y0 + oh + 0.22, cz, ow1 + 0.9, 0.44, th + 0.05, rotY, 0.95); }   // lintel
    y += ch; row++; }
}

// ---------------- the citadel ----------------
// stone houses on the saddle (roofless, gabled), the doorway axis, the Intihuatana mound
const DOOR_X = -12, DOOR_Z0 = 22, DOOR_DZ = 4.4, NDOOR = 8;
for (let i = 0; i < NDOOR; i++) { const z = DOOR_Z0 - i * DOOR_DZ; doorway(DOOR_X, z, 0, 0, { w0: 1.35, w1: 0.98, h: 2.55, wall: 6.5, hh: 3.5 + (i % 3) * 0.4 }); }
// side walls of the passage
wall(DOOR_X - 3.25, DOOR_Z0 + 0.5, DOOR_X - 3.25, DOOR_Z0 - NDOOR * DOOR_DZ + 3, 0, 3.4, 0.8);
wall(DOOR_X + 3.25, DOOR_Z0 + 0.5, DOOR_X + 3.25, DOOR_Z0 - NDOOR * DOOR_DZ + 3, 0, 3.0, 0.8);
// houses
const HOUSES = []; for (let i = 0; i < 22; i++) { const x = -60 + rnd() * 110, z = -55 + rnd() * 95; if (Math.abs(x - DOOR_X) < 11 && z < 38 && z > -26) continue;   // keep the doorway walk clear if (Math.hypot(x + 36, z + 44) < 18 || Math.hypot(x, z * 0.75) > 58) continue;
  const w = 5 + rnd() * 5, d = 4 + rnd() * 4, h = 2.4 + rnd() * 1.4, r = Math.round(rnd() * 2) * Math.PI / 2 + (rnd() - 0.5) * 0.15; HOUSES.push([x, z, w, d, h, r]); }
for (const [x, z, w, d, h, r] of HOUSES) { const c = Math.cos(r), s = Math.sin(r); const pt = (u, v) => [x + u * c + v * s, z - u * s + v * c];
  const [a, b, cc, dd] = [pt(-w / 2, -d / 2), pt(w / 2, -d / 2), pt(w / 2, d / 2), pt(-w / 2, d / 2)];
  wall(a[0], a[1], b[0], b[1], 0, h, 0.7, [w * 0.4, w * 0.6, 2.0]); wall(b[0], b[1], cc[0], cc[1], 0, h + 1.6, 0.7); wall(cc[0], cc[1], dd[0], dd[1], 0, h, 0.7); wall(dd[0], dd[1], a[0], a[1], 0, h + 1.6, 0.7); }
// Intihuatana: a stepped mound of four rings, each exactly seven risers high, platforms flush with the ring tops
for (let k = 0; k < 4; k++) { const r = RING_R(k), y0 = k * RING_H;
  wall(INTI.x - r, INTI.z - r, INTI.x + r, INTI.z - r, y0, RING_H, 1.0); wall(INTI.x + r, INTI.z - r, INTI.x + r, INTI.z + r, y0, RING_H, 1.0);
  wall(INTI.x + r, INTI.z + r, INTI.x - r, INTI.z + r, y0, RING_H, 1.0); wall(INTI.x - r, INTI.z + r, INTI.x - r, INTI.z - r, y0, RING_H, 1.0);
  const top = new THREE.Mesh(new THREE.BoxGeometry(2 * r - 0.98, 0.2, 2 * r - 0.98), toon(0x6f9a4a)); top.position.set(INTI.x, y0 + RING_H - 0.1, INTI.z); top.userData.ground = true; S.add(top); }
{ const st = new THREE.Mesh(new THREE.BoxGeometry(1.6, 1.0, 1.1), toon(0xc8c4b8, { map: granTex })); st.position.set(INTI.x, INTI_TOP + 0.5, INTI.z - 0.6); st.userData.ground = true; S.add(st);
  const post = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.85, 0.42), toon(0xc8c4b8, { map: granTex })); post.position.set(INTI.x + 0.25, INTI_TOP + 1.4, INTI.z - 0.6); post.rotation.y = 0.4; S.add(post); }
// terrace retaining walls: one course-built wall per tread edge, grass on top (from the terrain)
for (let i = 1; i <= TERR.n; i++) { const x = TERR.x0 + TERR.step * (i - 1); wall(x, TERR.z0 + 4, x, TERR.z1 - 4, -TERR.rise * i, TERR.rise + 0.25, 0.8); }
// the Sun Gate: a stone gatehouse on the ridge, its trapezoid opening facing the citadel
const GY = surfY(GATE.x, GATE.z), GROT = Math.atan2(-GATE.x, -GATE.z);
doorway(GATE.x, GATE.z, GROT, GY - 0.4, { w0: 2.4, w1: 1.8, h: 3.4, wall: 9, hh: 4.8, th: 1.6 });
{ const ux = Math.cos(GROT), uz = -Math.sin(GROT); for (const s of [-1, 1]) wall(GATE.x + ux * s * 4.5, GATE.z + uz * s * 4.5, GATE.x + ux * s * 9, GATE.z + uz * s * 9, GY - 0.6, 3.2, 1.2, null, surfY); }

// ---------------- stairs and routes ----------------
// lay a StairPath in stone: a tread under every planted foot on the flights, paving on the landings
function buildStair(P, w, wallSide = 0) {
  const across = (s, y, depth, hgt) => { const [x, z] = P.xz(s), h = P.heading(s), ux = Math.cos(h), uz = -Math.sin(h); let o = -w / 2;
    while (o < w / 2 - 0.05) { const bw = Math.min(w / 2 - o, 0.32 + rnd() * 0.4); const m = o + bw / 2; block(x + ux * m, y - hgt / 2, z + uz * m, bw - 0.025, hgt, depth, h); o += bw; } };
  P.segs.forEach((g, gi) => {
    if (g.t === 'flight') for (let k = 1; k < g.n; k++) { const sA = g.s0 + R_OFF + RUN * k, top = g.y0 + RISE * k, bottom = P.y(sA + RUN) - 0.85; across(sA + RUN / 2, top, RUN + 0.012, top - bottom); }
    else { const prev = P.segs[gi - 1], next = P.segs[gi + 1]; const sA = prev ? prev.s0 + R_OFF + RUN * prev.n : 0, sB = next ? next.s0 + R_OFF + RUN : P.L;
      for (let sx = sA; sx < sB - 0.05;) { const len = Math.min(sB - sx, 0.55 + rnd() * 0.35); across(sx + len / 2, g.y0, len - 0.02, 0.6); sx += len; } } });
  // a low retaining wall on the uphill side, set back clear of his arms
  if (wallSide) for (let sx = 2; sx < P.L - 3; sx += 2.6) { const [x, z] = P.xz(sx), h = P.heading(sx), lx = Math.cos(h), lz = -Math.sin(h);
    const up = H0(x + lx * 3, z + lz * 3) > H0(x - lx * 3, z - lz * 3) ? 1 : -1, off = w / 2 + 0.75;
    const [x2, z2] = P.xz(sx + 2.6); const a = [x + lx * up * off, z + lz * up * off], b = [x2 + lx * up * off, z2 + lz * up * off];
    const y0 = P.y(sx) - 0.35, y1 = P.y(sx + 2.6) - 0.35; if (surfY(a[0], a[1]) < y0 + 0.3 || surfY(b[0], b[1]) < y1 + 0.3) continue;   // only where the bank it holds is really there
    wall(a[0], a[1], b[0], b[1], y0, 1.0 + rnd() * 0.5, 0.6, null, (px, pz) => lerp(y0, y1, clamp01(Math.hypot(px - a[0], pz - a[1]) / 2.6))); } }
buildStair(P_HUAYNA, 1.3, 1); buildStair(P_RIVER, 1.4, 1); buildStair(P_INTI, 1.6, 0);
const SUMMIT = P_HUAYNA.at(P_HUAYNA.L);
const R_GATE_TRAIL = new Route(GATE_TRAIL_PTS.map((p) => [p[0], p[1] - 0.28, p[2]]));
const R_TERRACE = (i) => { const x = TERR.x0 + TERR.step * (i - 0.5); return new Route([[x, -TERR.rise * i + 0.02, TERR.z1 - 8], [x, -TERR.rise * i + 0.02, TERR.z0 + 8]]); };
const R_DOORS = new Route([[DOOR_X, 0.02, DOOR_Z0 + 8], [DOOR_X, 0.02, DOOR_Z0 - NDOOR * DOOR_DZ - 4]]);

// a dense jungle coat on Huayna Picchu and the slopes round the citadel: small crowns packed tight
{ const N = 55000, im = new THREE.InstancedMesh(CROWN, toon(0xffffff), N); im.material.userData.outlineParameters = { thickness: 0.001 };
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), col = new THREE.Color(); let n = 0, tries = 0;
  while (n < N && tries < N * 10) { tries++; const a = rnd() * 6.283, r = Math.sqrt(rnd()); const onH = rnd() < 0.7;
    const x = onH ? HUAYNA.x + Math.cos(a) * r * 200 : Math.cos(a) * (90 + r * 160), z = onH ? HUAYNA.z + Math.sin(a) * r * 200 : Math.sin(a) * (90 + r * 160) * 1.2, y = surfY(x, z);
    if (y < -260 || terraceY(x, z) !== null || Math.hypot(x, z * 0.75) < 82) continue;
    const e = 1.5, sl = Math.hypot(surfY(x + e, z) - surfY(x - e, z), surfY(x, z + e) - surfY(x, z - e)) / (2 * e); if (sl > 7 || (sl > 3 && rnd() < 0.2)) continue;
    if (nearRoute(x, z, 3.2 + rnd() * 2) || nearClear(x, z, 5)) continue;
    const s = 1.4 + rnd() * 1.8; q.setFromEuler(new THREE.Euler(rnd() * 0.4, rnd() * 6, rnd() * 0.4)); m4.compose(V3(x, y + s * 0.25, z), q, V3(s, s * (0.6 + rnd() * 0.3), s)); im.setMatrixAt(n, m4);
    const v = 0.6 + rnd() * 0.6; col.setRGB((0.09 + 0.07 * rnd()) * v, (0.24 + 0.12 * rnd()) * v, (0.09 + 0.05 * rnd()) * v); im.setColorAt(n, col); n++; }
  im.count = n; im.instanceColor.needsUpdate = true; S.add(im); }

// ---------------- instancing the granite ----------------
{ const im = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), toon(0xffffff, { map: granTex }), BLOCKS.length); im.material.userData.outlineParameters = { thickness: 0.0024 };
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), col = new THREE.Color();
  BLOCKS.forEach(([x, y, z, w, h, d, r, tint], i) => { q.setFromAxisAngle(V3(0, 1, 0), r); m4.compose(V3(x, y, z), q, V3(w, h, d)); im.setMatrixAt(i, m4);
    col.setRGB(tint * (0.98 + rnd() * 0.04), tint * 0.97, tint * (0.9 + rnd() * 0.05)); im.setColorAt(i, col); });
  im.instanceColor.needsUpdate = true; im.userData.ground = true; S.add(im); window.__blocks = im; }

// ---------------- llamas (grazing on the terraces) ----------------
const LLAMAS = [];
{ const lm = toon(0xd8ccb8), lm2 = toon(0x4a3a30);
  for (let i = 0; i < 7; i++) { const g = new THREE.Group(); const body = new THREE.Mesh(new THREE.CapsuleGeometry(0.32, 0.8, 4, 8), i % 3 === 2 ? lm2 : lm); body.rotation.z = Math.PI / 2; body.position.y = 1.0; g.add(body);
    for (const [lx, lz] of [[-0.35, -0.15], [-0.35, 0.15], [0.35, -0.15], [0.35, 0.15]]) { const l = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.05, 0.8, 5), body.material); l.position.set(lx, 0.45, lz); g.add(l); }
    const neck = new THREE.Group(); neck.position.set(0.5, 1.1, 0); const nk = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.13, 0.8, 6), body.material); nk.position.y = 0.38; neck.add(nk);
    const hd = new THREE.Mesh(new THREE.BoxGeometry(0.34, 0.2, 0.18), body.material); hd.position.set(0.12, 0.8, 0); neck.add(hd); g.add(neck); g.userData = { neck, ph: rnd() * 6 };
    const ti = 10 + (i % 3), x = TERR.x0 + TERR.step * (ti - 0.5) + (rnd() - 0.5) * 1.5, z = -50 + i * 13; /* only on the lower terraces, which none of his routes use */ g.position.set(x, -TERR.rise * ti, z); g.rotation.y = rnd() * 6; S.add(g); LLAMAS.push(g); } }

// ---------------- sky, cloud sea, river ----------------
const SKY_U = { uT: { value: 0 }, uSun: { value: V3(0, 1, 0) }, uZen: { value: new THREE.Color() }, uHor: { value: new THREE.Color() }, uSunCol: { value: new THREE.Color() }, uStar: { value: 0 }, uMoon: { value: V3(-0.4, 0.5, 0.7).normalize() }, uMoonK: { value: 0 } };
const skyMat = noOutline(new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false, uniforms: SKY_U,
  vertexShader: `varying vec3 vD; void main(){ vD = normalize(position); gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
  fragmentShader: NOISE + `varying vec3 vD; uniform float uT, uStar, uMoonK; uniform vec3 uSun, uZen, uHor, uSunCol, uMoon;
    void main(){ vec3 d = normalize(vD); float y = d.y; float sd = max(dot(d, normalize(uSun)), 0.), md = max(dot(d, normalize(uMoon)), 0.);
      vec3 c = mix(uHor, uZen, smoothstep(-.05, .55, y));
      c += uSunCol * (pow(sd, 6.) * .35 + pow(sd, 60.) * .7); c = mix(c, uSunCol * 1.6 + .3, smoothstep(.9994, .9997, sd) * step(-.02, uSun.y));
      c += vec3(.55,.6,.8) * pow(md, 30.) * .5 * uMoonK; c = mix(c, vec3(.92,.94,1.), smoothstep(.9995, .9997, md) * uMoonK);
      vec2 sp = d.xz / max(y + .3, .05) * 80.; vec2 cell = floor(sp); vec2 fo = fract(sp) - .5;
      c += vec3(.9,.92,1.) * step(.94, h2(cell)) * smoothstep(.12, 0., length(fo)) * smoothstep(.02, .3, y) * uStar;
      // high cloud wisps lit by the sun
      float cl = smoothstep(.55, .85, fbm(d.xz / max(y + .08, .04) * .35 + vec2(uT * .004, 0.))) * smoothstep(.03, .18, y);
      c = mix(c, mix(uHor * 1.1, uSunCol + uHor * .4, pow(sd, 2.) * .8 + .2), cl * .55);
      gl_FragColor = vec4(c, 1.); }` }));
S.add(new THREE.Mesh(new THREE.SphereGeometry(4000, 48, 24), skyMat));
// the far Andes: layered ridges with snow, fading into the air
{ const mk = (r, hgt, n, col) => { const g = new THREE.CylinderGeometry(r, r, 1, n, 1, true); const p = g.attributes.position; for (let i = 0; i < p.count; i++) { const a = Math.atan2(p.getZ(i), p.getX(i));
      const hh = hgt * (0.45 + 0.55 * fbmj(a * 3 + r, r * 0.01) + 0.35 * Math.pow(Math.abs(Math.sin(a * 5 + r)), 6)); p.setY(i, p.getY(i) > 0 ? hh - 200 : -600); } g.computeVertexNormals();
      const m = new THREE.Mesh(g, noOutline(new THREE.MeshBasicMaterial({ color: col, side: THREE.BackSide, fog: true }))); S.add(m); return m; };
  window.__ridges = [mk(1700, 700, 220, 0x3a4a6a), mk(2300, 1150, 260, 0x5a6a8a), mk(3000, 1700, 300, 0x8a9ab8)]; }
// the cloud sea in the gorge, and a band that wraps Huayna Picchu
const CLOUD_U = { uT: { value: 0 }, uTop: { value: new THREE.Color() }, uBot: { value: new THREE.Color() }, uSun: { value: V3(0, 1, 0) }, uSunCol: { value: new THREE.Color() }, uA: { value: 1 } };
const cloudMat = noOutline(new THREE.ShaderMaterial({ transparent: true, depthWrite: false, fog: false, uniforms: CLOUD_U,
  vertexShader: `varying vec3 vW; void main(){ vW = (modelMatrix*vec4(position,1.)).xyz; gl_Position = projectionMatrix*viewMatrix*vec4(vW,1.); }`,
  fragmentShader: NOISE + `varying vec3 vW; uniform float uT, uA; uniform vec3 uTop, uBot, uSun, uSunCol;
    void main(){ vec2 p = vW.xz * .006 + vec2(uT * .006, uT * .002); float n = fbm(p) * .65 + fbm(p * 3.1 + 4.) * .35;
      float dens = smoothstep(.32, .62, n); vec3 c = mix(uBot, uTop, smoothstep(.4, .8, n));
      float lit = pow(max(dot(normalize(vec3(uSun.x, .25, uSun.z)), normalize(vec3(dFdx(n), .02, dFdy(n)))), 0.), 2.);
      c += uSunCol * smoothstep(.5, .9, n) * .35;
      float fade = smoothstep(2400., 900., length(vW.xz - cameraPosition.xz)) * .3 + .7;
      gl_FragColor = vec4(c, dens * uA * fade); }`, extensions: { derivatives: true } }));
const cloudSea = new THREE.Mesh(new THREE.PlaneGeometry(6000, 6000), cloudMat); cloudSea.rotation.x = -Math.PI / 2; cloudSea.position.y = -150; S.add(cloudSea);
const cloudSea2 = new THREE.Mesh(new THREE.PlaneGeometry(6000, 6000), cloudMat); cloudSea2.rotation.x = -Math.PI / 2; cloudSea2.position.y = -175; S.add(cloudSea2);
const cloudBand = new THREE.Mesh(new THREE.RingGeometry(40, 900, 64, 1), cloudMat); cloudBand.rotation.x = -Math.PI / 2; cloudBand.position.set(HUAYNA.x, 150, HUAYNA.z); cloudBand.visible = false; S.add(cloudBand);
// the river: white water in the gorge
{ const rv = new THREE.Mesh(new THREE.PlaneGeometry(26, 2400, 1, 200), noOutline(new THREE.ShaderMaterial({ fog: false, uniforms: { uT: CLOUD_U.uT },
    vertexShader: `varying vec2 vUv; void main(){ vUv = uv; vec3 p = position; p.x += sin(p.y * .008) * 160. + sin(p.y * .03) * 30.; gl_Position = projectionMatrix*modelViewMatrix*vec4(p,1.); }`,
    fragmentShader: NOISE + `varying vec2 vUv; uniform float uT; void main(){ float n = fbm(vec2(vUv.x * 8., vUv.y * 300. - uT * 3.)); gl_FragColor = vec4(mix(vec3(.25,.32,.38), vec3(.85,.9,.95), smoothstep(.45, .75, n)), 1.); }` })));
  rv.rotation.x = -Math.PI / 2; rv.position.set(330, FLOOR + 2, 0); S.add(rv); }

// ---------------- light and air ----------------
const keyL = new THREE.DirectionalLight(0xffffff, 2); S.add(keyL); S.add(keyL.target);
const hemi = new THREE.HemisphereLight(0x8899cc, 0x334422, 1.2); S.add(hemi);
S.fog = new THREE.Fog(0x8899aa, 200, 2600);
const soft = (() => { const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d'); const gr = g.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.35, 'rgba(255,255,255,.45)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c); })();
// mist puffs drifting through the frame near him (cloud he walks through)
const MN = 160, mGeo = new THREE.BufferGeometry(), mPos = new Float32Array(MN * 3), mSeed = []; for (let i = 0; i < MN; i++) mSeed.push([(rnd() - 0.5) * 70, rnd() * 18 - 6, (rnd() - 0.5) * 70, rnd()]);
mGeo.setAttribute('position', new THREE.BufferAttribute(mPos, 3));
const mist = new THREE.Points(mGeo, new THREE.PointsMaterial({ map: soft, size: 18, color: 0xc8d0e0, transparent: true, opacity: 0.0, depthWrite: false, fog: false })); mist.frustumCulled = false; S.add(mist);
// gold frequency rings (the drop): flat rings that roll out from his feet on the beat
const RING_N = 4, rings = []; for (let i = 0; i < RING_N; i++) { const r = new THREE.Mesh(new THREE.RingGeometry(0.86, 1.0, 128), noOutline(new THREE.MeshBasicMaterial({ color: 0xffc860, transparent: true, opacity: 0, blending: THREE.NormalBlending, depthWrite: false, side: THREE.DoubleSide, fog: false })));
  r.rotation.x = -Math.PI / 2; S.add(r); rings.push(r); }

// ---------------- time of day ----------------
const C = (h) => new THREE.Color(h);
const TOD = {
  night: { sun: V3(-0.3, -0.3, -0.8), key: V3(-0.4, 0.55, 0.7), keyCol: C(0xa8bce8), keyI: 1.4, zen: C(0x050a1c), hor: C(0x1e3058), sunCol: C(0x000000), star: 1, moon: 1, hemi: [C(0x5a6c9c), C(0x141a24), 1.5], fog: [C(0x1c2a48), 300, 2600], cloud: [C(0x6a7aa8), C(0x1c2848)], expo: 1.25 },
  blue: { sun: V3(0.6, -0.04, -0.3), key: V3(0.3, 0.6, 0.2), keyCol: C(0x9ab0e8), keyI: 1.2, zen: C(0x14306a), hor: C(0x7a8ab8), sunCol: C(0xffa070), star: 0.25, moon: 0.4, hemi: [C(0x7a90c8), C(0x202430), 1.6], fog: [C(0x5a6c9c), 250, 2600], cloud: [C(0xb8c4e0), C(0x4a5a88)], expo: 1.2 },
  sunrise: { sun: V3(0.75, 0.12, -0.35), key: V3(0.75, 0.2, -0.35), keyCol: C(0xffc080), keyI: 3.0, zen: C(0x3a6ab0), hor: C(0xffc8a0), sunCol: C(0xffb060), star: 0, moon: 0, hemi: [C(0xa8b8e0), C(0x504030), 1.3], fog: [C(0xd8b8a8), 250, 2800], cloud: [C(0xfff0e0), C(0xa89ab8)], expo: 1.05 },
  day: { sun: V3(0.4, 0.85, -0.2), key: V3(0.4, 0.85, -0.2), keyCol: C(0xfff6e8), keyI: 2.8, zen: C(0x2a62c0), hor: C(0xc8daf0), sunCol: C(0xfff0d0), star: 0, moon: 0, hemi: [C(0xb8ccf0), C(0x4a5030), 1.4], fog: [C(0xb8cce4), 300, 3000], cloud: [C(0xffffff), C(0xb0bcd4)], expo: 1.0 },
  dusk: { sun: V3(-0.8, 0.05, 0.3), key: V3(-0.8, 0.12, 0.3), keyCol: C(0xff9a6a), keyI: 2.4, zen: C(0x1e2a5a), hor: C(0xf08a6a), sunCol: C(0xff7a40), star: 0.15, moon: 0.3, hemi: [C(0x9a90c8), C(0x4a3a30), 1.9], fog: [C(0xb08a90), 250, 2600], cloud: [C(0xffb8a0), C(0x6a5a88)], expo: 1.1 },
};
let TOD_CUR = TOD.day;
function setTOD(a, b = null, k = 0) { const L = {}; const A_ = TOD[a], B_ = b ? TOD[b] : A_;
  const mix = (x, y) => (x.isColor ? x.clone().lerp(y, k) : x.isVector3 ? x.clone().lerp(y, k).normalize() : Array.isArray(x) ? x.map((v, i) => mix(v, y[i])) : lerp(x, y, k));
  for (const key in A_) L[key] = mix(A_[key], B_[key]);
  SKY_U.uSun.value.copy(L.sun); SKY_U.uZen.value.copy(L.zen); SKY_U.uHor.value.copy(L.hor); SKY_U.uSunCol.value.copy(L.sunCol); SKY_U.uStar.value = L.star; SKY_U.uMoonK.value = L.moon;
  keyL.color.copy(L.keyCol); keyL.intensity = L.keyI; hemi.color.copy(L.hemi[0]); hemi.groundColor.copy(L.hemi[1]); hemi.intensity = L.hemi[2];
  S.fog.color.copy(L.fog[0]); S.fog.near = L.fog[1]; S.fog.far = L.fog[2];
  CLOUD_U.uTop.value.copy(L.cloud[0]); CLOUD_U.uBot.value.copy(L.cloud[1]); CLOUD_U.uSun.value.copy(L.sun); CLOUD_U.uSunCol.value.copy(L.sunCol);
  for (const r of window.__ridges) r.material.color.copy(L.fog[0]).lerp(L.zen, 0.15);
  window.__ridges[0].material.color.copy(L.fog[0]).multiplyScalar(0.72); window.__ridges[1].material.color.copy(L.fog[0]).multiplyScalar(0.86);
  window.__ridges[2].material.color.copy(L.fog[0]).lerp(C(0xffffff), 0.25);
  renderer.toneMappingExposure = L.expo; TOD_CUR = L; return L; }

// ---------------- him ----------------
const hero = makeHero(gWalk); S.add(hero.root);
const strip = (c) => { c.tracks = c.tracks.filter((tr) => !/Hips\.position$/.test(tr.name)); return c; };
// the stair clip climbs on its own (0.44 m up, 0.48 m forward per cycle): keep its bob, take out the drift; the route lifts him
const detrend = (c) => { const tr = c.tracks.find((x) => /Hips\.position$/.test(x.name)); if (!tr) return c; const v = tr.values, n = v.length / 3, T = tr.times[n - 1] - tr.times[0] || 1;
  const d = [v[3 * n - 3] - v[0], v[3 * n - 2] - v[1], v[3 * n - 1] - v[2]]; for (let i = 0; i < n; i++) { const f = (tr.times[i] - tr.times[0]) / T; v[3 * i] -= d[0] * f; v[3 * i + 1] -= d[1] * f; v[3 * i + 2] -= d[2] * f; } return c; };
const CL = { walk: strip(gWalk.animations[0]), run: strip(gRun.animations[0]), sprint: strip(gSprint.animations[0]), climb: detrend(gStairs.animations[0]), idle: gIdle.animations[0], ready: gBoxIdle.animations[0] };
const ACT = Object.fromEntries(Object.entries(CL).map(([k, c]) => { const a = hero.mixer.clipAction(c); a.play(); a.setEffectiveWeight(0); return [k, a]; }));
function pose(ws) { for (const [k, a] of Object.entries(ACT)) { const v = ws[k]; a.setEffectiveWeight(v ? v[0] : 0); if (v) { const d = a.getClip().duration; a.time = v[2] ? Math.min(d - 1e-3, Math.max(0, v[1])) : ((v[1] % d) + d) % d; } } hero.mixer.update(0); }
// gaits: metres per clip cycle, measured from David's clips (stairs: two 0.4 m treads per cycle)
const GAIT = { walk: ['walk', 1.62], climb: ['climb', 0.8], jog: ['run', 2.9], sprint: ['sprint', 3.4] };
// move along a route from s0 to s1 between t0 and t1 at a steady pace with eased ends
function along(t, t0, t1, R, gait, s0 = 0, s1 = R.L, easeIn = true, easeOut = true) {
  const k = clamp01((t - t0) / (t1 - t0)); const a = easeIn ? 0.12 : 0, b = easeOut ? 0.12 : 0, tot = 1 - a / 2 - b / 2;
  const e = (k < a ? k * k / (2 * a) : k > 1 - b ? 1 - a / 2 - b / 2 - (1 - k) * (1 - k) / (2 * b) : k - a / 2) / tot;
  const d = s0 + clamp01(e) * (s1 - s0), p = R.at(d); let h = R.heading(d); if (s1 < s0) h += Math.PI;
  const [clip, stride] = GAIT[gait]; const ph = Math.abs(d - s0) / stride * CL[clip].duration;
  const slow = Math.max(easeIn ? 1 - sstep(0, 0.06, k) : 0, easeOut ? sstep(0.94, 1, k) : 0);
  hero.root.position.copy(p); hero.root.rotation.y = h; pose({ [clip]: [1 - slow * 0.8, ph], idle: [slow * 0.8, t - t0] }); return { p, h, d }; }
function stand(t, t0, p, h, mv = 'idle') { hero.root.position.copy(p); hero.root.rotation.y = h; pose({ [mv]: [1, t - t0] }); }
const heroAt = (dy = 1.0) => hero.root.position.clone().add(V3(0, dy, 0));

const cam0 = new THREE.PerspectiveCamera(40, W / H, 0.1, 9000);
const A = S, camA = cam0, B = null;
window.SC = { cam: cam0, hero, surfY };
