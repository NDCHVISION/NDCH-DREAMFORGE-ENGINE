
// ================= timeline =================
const DUR = MAP.dur;
const lerp3 = (a, b, k) => a.map((v, i) => v + (b[i] - v) * k);
// a camera never goes under the ground it looks over
const cam = (p, l, f) => { const g = surfY(p[0], p[2]) + 0.5; cam0.position.set(p[0], Math.max(p[1], g), p[2]); cam0.lookAt(...l); cam0.fov = f; cam0.updateProjectionMatrix(); };
// anything solid the camera must not sit behind or inside
const SOLIDS = S.children.filter((o) => o.isMesh && o !== hero.root && !['ShaderMaterial', 'MeshBasicMaterial'].includes(o.material.type));
const RC = new THREE.Raycaster();
const relCam = (o, l, f) => { const p = hero.root.position, h = hero.root.rotation.y, c = Math.cos(h), s = Math.sin(h);
  // o, l in his frame: x right, y up, z forward
  const tw = (v) => [p.x + v[0] * c + v[2] * s, p.y + v[1], p.z - v[0] * s + v[2] * c];
  // if stone, tree or hill stands between him and the lens, bring the lens in front of it
  const want = V3(...tw(o)), head = p.clone().add(V3(0, 1.3, 0)), dir = want.clone().sub(head), dist = dir.length(); dir.normalize();
  RC.set(head, dir); RC.far = dist; RC.near = 0.35; const hit = RC.intersectObjects(SOLIDS, false)[0];
  window.__hit = hit ? [hit.object.type, hit.object.geometry.type, hit.distance.toFixed(2), dist.toFixed(2), h.toFixed(2)] : ['none', dist.toFixed(2), h.toFixed(2)];
  const at = hit ? head.clone().addScaledVector(dir, Math.max(0.6, hit.distance - 0.35)) : want; cam([at.x, at.y, at.z], tw(l), f); };
let MIST = 0;
function world(t) {
  base.scene = S; base.camera = cam0;
  bloom.strength = 0.5; bloom.threshold = 0.78; bloom.radius = 0.5;
  const U = grade.uniforms; U.uTint.value.set(1, 1, 1); U.uKaleido.value = 0; U.uWarp.value = 0; U.uSpeed.value = 0; U.uImpact.value = 0;
  SKY_U.uT.value = t; CLOUD_U.uT.value = t;
  keyL.position.copy(TOD_CUR.key).multiplyScalar(400).add(hero.root.position); keyL.target.position.copy(hero.root.position);
  // mist drifting through near him
  const hp = hero.root.position; for (let i = 0; i < MN; i++) { const [x, y, z, s] = mSeed[i]; mPos.set([hp.x + x + ((t * 1.5 + s * 70) % 70) - 35, hp.y + y, hp.z + z], i * 3); }
  mGeo.attributes.position.needsUpdate = true; mist.material.opacity = MIST; mist.material.color.copy(TOD_CUR.cloud[0]);
  for (const g of LLAMAS) g.userData.neck.rotation.z = -0.6 + 0.5 * Math.sin(t * 0.6 + g.userData.ph) * Math.sin(t * 0.17 + g.userData.ph * 2);
}
// look-test view: ?mode=view&tod=day&cam=x,y,z&look=x,y,z&fov=40&at=huayna:0.5
function shotView(t) {
  const n = (k, d) => (P.get(k) ? P.get(k).split(',').map(Number) : d);
  setTOD(P.get('tod') || 'day');
  const at = (P.get('at') || 'doors:0.3').split(':'); const SP = { huayna: P_HUAYNA, river: P_RIVER, inti: P_INTI }[at[0]];
  if (SP) pathMove(SP, +at[1] * SP.T); else { const R = { trail: R_GATE_TRAIL, doors: R_DOORS, terrace: R_TERRACE(3) }[at[0]]; go(R, +at[1] * R.L, 'walk'); }
  MIST = +(P.get('mist') || 0);
  world(t);
  const c = n('cam', null), l = n('look', null);
  if (c && l) cam(c, l, +(P.get('fov') || 40)); else relCam(n('rel', [1.5, 1.4, -4.5]), n('rl', [0, 1.2, 4]), +(P.get('fov') || 40));
}

// ---------------- the film: 15 shots on the treatment's timings (snap to the real song map once it lands) ----------------
const SPD = { walk: 1.3, climb: 1.2, jog: 2.8 };
// put him at distance d on route R in a gait (phase locked to distance, so feet never skate)
// walk or run along a level Route, phase locked to distance so the feet never skate; on a slope the root settles so
// the lower foot rests on the ground actually drawn
function go(R, d, gait) { d = clamp(d, 0, R.L); const p = R.at(d), h = R.heading(d), [clip, stride] = GAIT[gait];
  hero.root.position.copy(p); hero.root.rotation.y = h; pose({ [clip]: [1, d / stride * CL[clip].duration] });
  hero.root.position.y -= clamp(footGap(), -0.3, 0.3); return p; }
// how far his lowest contact (ankle 0.10 or toe joint 0.03 above the sole) is above the drawn ground
function footGap() { hero.root.updateMatrixWorld(true); let m = 1e9;
  for (const f of FEET) { const q = f.getWorldPosition(V3(0, 0, 0)); m = Math.min(m, q.y - (groundAt(q.x, q.z, q.y) + 0.1)); }
  for (const f of TOES) { const q = f.getWorldPosition(V3(0, 0, 0)); m = Math.min(m, q.y - (groundAt(q.x, q.z, q.y) + 0.024)); }
  return m < 1e8 ? m : 0; }
const FEET = []; hero.root.traverse((o) => { if (o.isBone && /(Left|Right)Foot$/.test(o.name)) FEET.push(o); });
const TOES = []; hero.root.traverse((o) => { if (o.isBone && /(Left|Right)ToeBase$/.test(o.name)) TOES.push(o); });
// up a StairPath at time tt: landings walked, flights climbed with the stair clip at phase 0 on each bottom tread
function pathMove(Pth, tt) { const s = Pth.sAt(tt), h = Pth.heading(s);
  let walked = 0; for (const q of Pth.segs) { if (q.s0 >= s) break; if (q.t !== 'flight') walked += Math.min(s, q.s1) - q.s0; }
  // stair weight: 1 on a flight, easing in over the last 0.3 m of the landing before it and out over the first 0.3 m after
  let w = 0, fl = null; for (const q of Pth.segs) if (q.t === 'flight') { const e = s <= q.s1 ? sstep(q.s0 - 0.3, q.s0, s) : 1 - sstep(q.s1, q.s1 + 0.3, s); if (e > w) { w = e; fl = q; } }
  const cph = fl ? ((s - fl.s0) / 0.48) * CL.climb.duration : 0, wph = walked / 1.62 * CL.walk.duration;
  hero.root.position.copy(Pth.at(s)); hero.root.rotation.y = h; pose({ climb: [w, cph], walk: [1 - w, wph] });
  if (w < 0.999) hero.root.position.y -= clamp(footGap(), -0.25, 0.3) * (1 - w);   // walking: the lower foot (heel or toes) rests on the stone; fades out on a flight, where the treads already sit under his plants
  return s; }
// arrive at the end of a path and stand: the last stride hands over to the standing pose across half a second
function arrivePath(Pth, tt, mv) { const over = tt - Pth.T, wgt = sstep(0, 0.5, over); const s = Pth.L;
  let walked = 0; for (const q of Pth.segs) if (q.t !== 'flight') walked += q.s1 - q.s0;
  hero.root.position.copy(Pth.at(s)); hero.root.rotation.y = Pth.heading(s); pose({ walk: [1 - wgt, walked / 1.62 * CL.walk.duration], [mv]: [wgt, over] }); }
function arrive(t, tStop, R, gait, mv) { const [clip, stride] = GAIT[gait]; const ph = R.L / stride * CL[clip].duration, w = sstep(0, 0.5, t - tStop);
  hero.root.position.copy(R.at(R.L)); hero.root.rotation.y = R.heading(R.L); pose({ [clip]: [1 - w, ph], [mv]: [w, t - tStop] }); }
// the ground actually drawn under a point, computed exactly from what is rendered: the terrain mesh's own triangles,
// the terrace treads, every stone block's top and the mound platforms (no guessing from a smooth formula)
const BHASH = new Map(); for (const bk of BLOCKS) { const [x, , z, w, , d] = bk, r = Math.hypot(w, d) / 2; for (let gx = Math.floor((x - r) / 2); gx <= Math.floor((x + r) / 2); gx++) for (let gz = Math.floor((z - r) / 2); gz <= Math.floor((z + r) / 2); gz++) { const key = gx + ',' + gz; if (!BHASH.has(key)) BHASH.set(key, []); BHASH.get(key).push(bk); } }
const blockLocal = (bk, px, pz) => { const [x, , z, , , , r] = bk, dx = px - x, dz = pz - z, c = Math.cos(r), sn = Math.sin(r); return [dx * c - dz * sn, dx * sn + dz * c]; };
function meshGrid(x, z, cx, cz, sx, sz, nx, nz, sink) { const u0 = (x - (cx - sx / 2)) / (sx / nx), v0 = (z - (cz - sz / 2)) / (sz / nz);
  if (u0 < 0 || v0 < 0 || u0 >= nx || v0 >= nz) return null; const ix = Math.floor(u0), iz = Math.floor(v0), u = u0 - ix, v = v0 - iz;
  const X = (i) => cx - sx / 2 + i * sx / nx, Z = (j) => cz - sz / 2 + j * sz / nz, H = (i, j) => meshY(X(i), Z(j)) - sink;
  const ha = H(ix, iz), hb = H(ix, iz + 1), hc = H(ix + 1, iz + 1), hd = H(ix + 1, iz);
  return u + v <= 1 ? ha + u * (hd - ha) + v * (hb - ha) : hc + (1 - u) * (hb - hc) + (1 - v) * (hd - hc); }
function groundAt(x, z, y) {
  let g = meshGrid(x, z, 50, -80, 560, 760, 430, 580, 0); if (g === null) g = meshGrid(x, z, 0, 0, 2800, 2800, 360, 360, 2) ?? surfY(x, z);
  const t = terraceY(x, z); if (t !== null && z > TERR.z0 + 4 && z < TERR.z1 - 4) g = Math.max(g, t);
  const L = BHASH.get(Math.floor(x / 2) + ',' + Math.floor(z / 2)); if (L) for (const bk of L) { const [lx, lz] = blockLocal(bk, x, z); const top = bk[1] + bk[4] / 2;
    if (Math.abs(lx) <= bk[3] / 2 && Math.abs(lz) <= bk[5] / 2 && top <= y + 0.35) g = Math.max(g, top); }
  for (let k = 0; k < 4; k++) { const r = RING_R(k) - 0.49; if (Math.abs(x - INTI.x) < r && Math.abs(z - INTI.z) < r && (k + 1) * RING_H <= y + 0.35) g = Math.max(g, (k + 1) * RING_H); }
  return g; }
// beat and bar phase from the song's real beats (falls back to the grid)
const lastIdx = (A, t) => { let lo = 0, hi = A.length - 1; if (!A.length || t < A[0]) return -1; while (lo < hi) { const m = (lo + hi + 1) >> 1; if (A[m] <= t) lo = m; else hi = m - 1; } return lo; };
const phase = (A, t, L) => { const i = lastIdx(A, t); if (i < 0) return 0; const nx = A[i + 1] ?? A[i] + L; return clamp01((t - A[i]) / (nx - A[i])); };
const bt = (t) => phase(MAP.beats, t, BEAT), barK = (t) => phase(MAP.down, t, BAR), beatN = (t) => lastIdx(MAP.beats, t);
// shot starts on the song's sections (FREQ 005 take 1, 4:40.6, 123.2 BPM): see prep/songmap.json
const SH = [0, 15.4, 30.04, 43.68, 59.27, 82.65, 96.29, 104.09, 121.63, 137.22, 158.65, 173.26, 190.8, 206.39, 225.88, 245.36, 265.8, 272.6, DUR];
// cuts inside a shot land on the nearest downbeat (and the gate treats them as cuts)
const onDown = (t) => MAP.down.reduce((a, b) => (Math.abs(b - t) < Math.abs(a - t) ? b : a), MAP.down[0]);
const INCUT = { 4: onDown(lerp(SH[4], SH[5], 0.5)), 9: onDown(lerp(SH[9], SH[10], 0.5)), 13: onDown(lerp(SH[13], SH[14], 0.3)) };
const RIV_A = (() => { const f = P_RIVER.segs.find((g) => g.t === 'flight' && g.t0 > 16 && g.t1 - g.t0 > 2.5); return f ? f.t0 + 0.6 : 16; })();   // the loop seam lands mid-flight
function riverClimb(tt) { return pathMove(P_RIVER, RIV_A + tt); }
const hua = (tt) => pathMove(P_HUAYNA, tt);
const huaEnd = (t) => pathMove(P_HUAYNA, P_HUAYNA.T - (SH[13] - t));   // shots 10-13 climb the last stretch and reach the top exactly as the summit shot begins
const R_GATE_IN = (() => { const fx = Math.sin(GROT), fz = Math.cos(GROT); // outside the gate -> through it
  return groundRoute([[GATE.x - fx * 26, GATE.z - fz * 26], [GATE.x - fx * 12, GATE.z - fz * 12], [GATE.x, GATE.z], [GATE.x + fx * 6, GATE.z + fz * 6]], 0.02); })();
const SUN_DIR = () => TOD_CUR.sun.clone().normalize();
function pulseRingsOld(t, on) { const p = hero.root.position; rings.forEach((r, i) => { const k = (bt(t) + i / RING_N) % 1; r.position.set(p.x, p.y + 0.06, p.z); r.scale.setScalar(0.5 + k * 60); r.material.opacity = on * (1 - k) * 0.85; }); }
// gold rings roll out from him once a bar, slow and wide; they fade in and out, never flash
function pulseRings(t, on) { const p = hero.root.position; rings.forEach((r, i) => { const k = (barK(t) + i / RING_N) % 1; r.position.set(p.x, p.y + 0.12, p.z); r.scale.setScalar(0.8 + k * 22);
  r.material.opacity = on * Math.sin(Math.PI * k) * 0.9; r.material.color.setRGB(1, 0.74, 0.28); }); }
// a slow drift of the grade through gold, violet and teal over eight bars: smooth, no hard switches
const drift = (t) => { const a = (t / (BAR * 8)) * Math.PI * 2; return [1 + 0.08 * Math.sin(a), 0.97 + 0.03 * Math.sin(a + 2.1), 0.94 + 0.08 * Math.sin(a + 4.2)]; };
function film(t) {
  let i = 0; while (i < SH.length - 2 && t >= SH[i + 1]) i++; const t0 = SH[i], t1 = SH[i + 1], k = (t - t0) / (t1 - t0), lt = t - t0;
  MIST = 0; cloudBand.visible = false; pulseRings(t, 0); let tint = null; const U = () => grade.uniforms;
  switch (i) {
    case 0: case 17: { // moonlit stair in cloud, low side track; the last shot runs into the first (loop seam)
      setTOD('night'); MIST = 0.35; riverClimb(i === 0 ? lt : t - DUR); world(t); relCam([-2.2, 1.4, -1.6], [0, 1.0, 0.3], 44); break; }
    case 1: { setTOD('night'); riverClimb(SH[1] + lt); world(t); const p = hero.root.position, e = sstep(0, 1, k);           // crane up and away
      cam([p.x + 20 + 70 * e, p.y + 8 + 80 * e, p.z + 30 + 40 * e], [p.x, p.y + lerp(1, -30, e), p.z], lerp(30, 45, e)); break; }
    case 2: { setTOD('night', 'blue', k * 0.6); MIST = 0.2; riverClimb(SH[2] + lt); world(t);                                  // kick enters: close, rising with him
      relCam([-0.9, lerp(1.6, 2.4, k), lerp(5.2, 4.4, k)], [0, lerp(0.8, 1.1, k), 0], 44); break; }
    case 3: { setTOD('blue'); go(R_GATE_IN, Math.min(R_GATE_IN.L * 0.85, R_GATE_IN.L * 0.85 - (t1 - t0) * SPD.walk + lt * SPD.walk), 'walk'); world(t);                // Sun Gate at blue hour
      relCam([0.4, 2.0, lerp(-4.6, -2.8, k)], [0, 1.0, 12], 48); break; }
    case 4: { // sunrise: through the gate to the edge of the pass, he stops and takes in the sanctuary as the sun clears the ridge
      setTOD('blue', 'sunrise', sstep(0, 0.35, k)); const d0 = R_GATE_IN.L * 0.85, walkT = (R_GATE_IN.L - d0) / SPD.walk;
      if (lt < walkT) go(R_GATE_IN, d0 + lt * SPD.walk, 'walk'); else arrive(lt, walkT, R_GATE_IN, 'walk', 'idle'); world(t);
      if (t < INCUT[4]) relCam([0.7, 3.2, -4.5], [0, -5, 20], 50); else { const e = sstep(INCUT[4], t1, t); relCam([lerp(-1.4, 0.6, e), lerp(0.9, 1.5, e), lerp(4.6, 2.8, e)], [0, 1.35, 0], 38); } tint = [1.07, 1.0, 0.9]; break; }
    case 5: { setTOD('sunrise', 'day', k * 0.5); const ti = 3 + Math.floor(lt / (BAR * 2)) % 6, R = R_TERRACE(ti);           // terraces, one per two bars
      go(R, 6 + (lt % (BAR * 2)) * SPD.jog, 'jog'); world(t); relCam([0.9, 1.6, 6.5], [0, 1.0, 0], 36); break; }
    case 6: { setTOD('day'); go(R_DOORS, 4 + lt * SPD.walk * 1.1, 'walk'); world(t); relCam([0, 1.5, 4.2], [0, 1.3, 0], 36); break; }  // doorways
    case 7: { // DROP 1: gold rings roll across the terraces from his steps, the doorways fold into a kaleidoscope
      setTOD('day'); const R = R_TERRACE(4); go(R, 4 + lt * SPD.jog * 0.8, 'jog'); pulseRings(t, 1); world(t);
      const e = sstep(0, 1, k); relCam([-2.5, lerp(3.5, 8, e), lerp(-6, -9, e)], [0, 0.4, 6], 46);   // behind and above him, rising slowly as the rings roll out across the terraces ahead
      tint = drift(lt); bloom.strength = 0.6; break; }
    case 8: { setTOD('day'); const tt = lt + Math.max(0, P_INTI.T - (t1 - t0 - 3));                                        // Intihuatana: up the mound, then he squares up
      if (tt < P_INTI.T) pathMove(P_INTI, tt); else arrivePath(P_INTI, tt, 'ready'); world(t);
      const p = hero.root.position, a = lt * 0.12; cam([p.x + Math.sin(a) * 5, p.y + 1.0, p.z + Math.cos(a) * 5], [p.x, p.y + 1.0, p.z], 36); break; }
    case 9: { setTOD('day'); huaEnd(t); world(t);                                                // Huayna Picchu: the stair begins
      if (t < INCUT[9]) relCam([1.6, 2.6, -4.2], [0, 1.2, 3], 46); else relCam([1.4, 1.7, -3.6], [0, 1.2, 5], 50); break; }
    case 10: { setTOD('day'); huaEnd(t); world(t);                            // higher: the drop on one side
      relCam([1.0, 2.0, -4.0], [0, 1.1, 1.5], 46); break; }
    case 11: { setTOD('day'); cloudBand.visible = true; MIST = 0.25; huaEnd(t); world(t);  // into the cloud
      relCam([1.0, 1.4, -3.4], [0, 1.2, 0.5], 44); break; }
    case 12: { // DROP 2: above the cloud line, rings roll out over the cloud sea, kaleidoscope on the bars
      setTOD('day'); cloudBand.visible = true; huaEnd(t); pulseRings(t, 1); world(t);
      const a = 0.6 * Math.sin(lt * 0.18); relCam([3.2 * Math.cos(a), 4.2, -6 + 2 * Math.sin(a)], [0, 1.0, 2], 46);   // slow arc behind and above him, the cloud sea beyond
      tint = drift(lt); bloom.strength = 0.6; break; }
    case 13: { setTOD('day'); cloudBand.visible = true; const p = SUMMIT, h = P_HUAYNA.heading(P_HUAYNA.L); { const w = sstep(INCUT[13], INCUT[13] + 1.0, t); hero.root.position.copy(p); hero.root.rotation.y = h; pose({ idle: [1 - w, lt], ready: [w, lt] }); } world(t);  // summit
      if (t < INCUT[13]) { const e = sstep(SH[13], INCUT[13], t); relCam([lerp(-7, -4, e), lerp(6, 4, e), lerp(-15, -10, e)], [0, 1.0, 2], 40); } else relCam([0.8, 1.1, 3.4], [0, 1.5, 0], 38); break; }
    case 14: { setTOD('day', 'dusk', k * 0.4); const m = Math.floor(lt / (BAR * 2)) % 4, mt = lt % (BAR * 2);                 // montage of the climb, cut every two bars
      if (m === 0) { hua(40 + mt); world(t); relCam([1.4, 1.7, -3.6], [0, 1.2, 5], 50); }
      else if (m === 1) { go(R_TERRACE(6), 8 + mt * SPD.jog, 'jog'); world(t); relCam([0.9, 1.6, 6.5], [0, 1.0, 0], 36); }
      else if (m === 2) { go(R_DOORS, 10 + mt * SPD.walk, 'walk'); world(t); relCam([0, 1.5, -3.6], [0, 1.4, 1], 36); }
      else { hua(25 + mt); world(t); relCam([0.6, 2.2, -3], [0, 1.0, 1], 44); } break; }
    case 15: { // dusk on the terraces with the llamas; the last drop rolls gold rings across them
      setTOD('dusk'); go(R_TERRACE(5), 4 + lt * SPD.jog * 0.45, 'jog'); const dropOn = t >= 259.0 ? 1 : 0; pulseRings(t, dropOn); world(t);
      relCam([-4, 3.5, -7], [0, 1.0, 1.5], 44); break; }
    case 16: { setTOD('dusk', 'night', sstep(0, 0.7, k)); MIST = 0.2 * k; riverClimb(t - DUR); world(t); relCam([-2.6, 1.6, -2], [0, 1.0, 0.4], 42); break; }
  }
  if (tint) grade.uniforms.uTint.value.set(...tint);
}
const SHOT = { view: shotView, film }[MODE] || shotView;
// pre-render gate (freq/circuit/qc_circuit.mjs). Ground is the geometry actually drawn under each foot (a ray onto it),
// and his body is tested against every stone block, platform and llama: no part of him may sit inside anything.
const inBlock = (q, m = 0.04) => { const L = BHASH.get(Math.floor(q.x / 2) + ',' + Math.floor(q.z / 2)); if (!L) return null;
  for (const [x, y, z, w, hh, d, r] of L) { const dx = q.x - x, dz = q.z - z, c = Math.cos(r), sn = Math.sin(r); const lx = dx * c - dz * sn, lz = dx * sn + dz * c;
    if (Math.abs(lx) < w / 2 - m && Math.abs(lz) < d / 2 - m && Math.abs(q.y - y) < hh / 2 - m) return [x, y, z]; } return null; };
const BODY = []; hero.root.traverse((o) => { if (o.isBone && /(Hips|Spine1|Spine2|Neck|Head|LeftArm|RightArm|LeftForeArm|RightForeArm|LeftHand|RightHand|LeftUpLeg|RightUpLeg|LeftLeg|RightLeg)$/.test(o.name)) BODY.push(o); });
const bodyHits = () => { hero.root.updateMatrixWorld(true); const out = [];
  for (const b of BODY) { const q = b.getWorldPosition(V3(0, 0, 0)), nm = b.name.replace(/^mixamorig\d*/, '');
    if (inBlock(q)) out.push(nm + ' in stone');
    const g = groundAt(q.x, q.z, q.y + 0.3); if (q.y < g - 0.06) out.push(nm + ' under ground');
    for (const l of LLAMAS) if (Math.hypot(q.x - l.position.x, q.z - l.position.z) < 0.9 && q.y - l.position.y < 1.9) out.push(nm + ' in a llama'); }
  return out; };
window.BODYHITS = (t) => { QC.pose(t); return bodyHits(); };
window.QC = { hero: hero.root, start: 0, end: DUR, cam: () => cam0, height: [1.6, 2.0],
  pose: (t) => { SHOT(t); hero.mixer.update(0); },
  ground: (x, z, y) => groundAt(x, z, y) + 0.1,
  barriers: [{ name: 'stone, ground or llama', crossed: () => bodyHits().length > 0 }],
  shots: (() => { const o = []; SH.slice(0, -1).forEach((t0, i) => { const t1 = SH[i + 1];
      if (i === 5 || i === 14) for (let a = t0, n = 0; a < t1 - 1e-6; a += BAR * 2, n++) o.push({ name: `shot${i + 1}.${n}`, t0: a, t1: Math.min(t1, a + BAR * 2), cut: a > 0, aims: true });   // two-bar cuts
      else if (INCUT[i]) { o.push({ name: 'shot' + (i + 1) + 'a', t0, t1: INCUT[i], cut: i > 0, aims: true }); o.push({ name: 'shot' + (i + 1) + 'b', t0: INCUT[i], t1, cut: true, aims: true }); }
      else o.push({ name: 'shot' + (i + 1), t0, t1, cut: i > 0, aims: true }); }); return o; })(),
  reveals: {} };
window.PROBE = () => { // climb-clip foot plants with the root climbing 0.436 up / 0.479 forward per cycle, facing +z
  const out = []; const D = CL.climb.duration, toes = []; hero.root.traverse((o) => { if (o.isBone && /(Left|Right)(Foot|ToeBase|Toe_End)$/.test(o.name)) toes.push(o); });
  for (let i = 0; i <= 120; i++) { const ph = i / 120; hero.root.position.set(0, 0.436 * ph, 0.479 * ph); hero.root.rotation.y = 0; pose({ climb: [1, ph * D] }); hero.root.updateMatrixWorld(true);
    out.push([+ph.toFixed(3), ...toes.map((o) => { const q = o.getWorldPosition(V3(0, 0, 0)); return [o.name.replace(/^mixamorig\d*/, ''), +q.x.toFixed(3), +q.y.toFixed(3), +q.z.toFixed(3)]; })]); }
  return out; };
window.DBG5 = (ts) => ts.map((t) => { QC.pose(t); hero.root.updateMatrixWorld(true); const o = [t];
  for (const f of [...FEET, ...TOES]) { const q = f.getWorldPosition(V3(0, 0, 0)); o.push(f.name.slice(-8) + ' ' + (q.y - groundAt(q.x, q.z, q.y) - 0.1).toFixed(2)); }
  return o.join(' | '); }).join('\n');
window.DBG6 = (t) => { QC.pose(t); hero.root.updateMatrixWorld(true); const P = P_HUAYNA, s = P.sAt(P.T - (SH[13] - t)), g = P.seg(s); const o = ['s ' + s.toFixed(3) + ' seg ' + g.t + ' s0 ' + g.s0.toFixed(2) + ' n ' + g.n + ' root ' + hero.root.position.y.toFixed(3) + ' head ' + P.heading(s).toFixed(3) + ' h-0.5 ' + P.heading(s - 0.5).toFixed(3) + ' h+0.5 ' + P.heading(s + 0.5).toFixed(3)];
  for (const f of [...FEET, ...TOES]) { const q = f.getWorldPosition(V3(0, 0, 0)); o.push(f.name.slice(-9) + ' y ' + q.y.toFixed(3) + ' g ' + groundAt(q.x, q.z, q.y).toFixed(3)); } return o.join('\n'); };
window.DBG7 = (t) => { QC.pose(t); hero.root.updateMatrixWorld(true); const o = ['root ' + hero.root.position.toArray().map((v) => v.toFixed(3))];
  for (const f of [...FEET, ...TOES]) { const q = f.getWorldPosition(V3(0, 0, 0)); o.push(f.name.slice(-9) + ' ' + q.toArray().map((v) => v.toFixed(3)) + ' g ' + groundAt(q.x, q.z, q.y).toFixed(3) + ' mesh ' + (meshGrid(q.x, q.z, 50, -80, 560, 760, 430, 580, 0) ?? 0).toFixed(3)); } return o.join('\n'); };
window.RIVINFO = () => ({ RIV_A, segs: P_RIVER.segs.map((g) => [g.t, +g.t0.toFixed(1), +g.t1.toFixed(1)]) });
window.DBG4 = () => { const P = P_HUAYNA, out = []; { const d = []; for (let s = 0; s <= P.L; s += 16) { const [x, z] = P.xz(s); d.push(s.toFixed(0) + ':' + (H0(x, z) - P.y(s)).toFixed(1)); } out.push('deficit ' + d.join(' ')); }
  out.push('huayna L ' + P.L.toFixed(1) + ' T ' + P.T.toFixed(1) + ' segs ' + P.segs.length + ' last ' + JSON.stringify(P.segs.slice(-3).map((g) => [g.t, +g.s0.toFixed(1), +g.s1.toFixed(1), +g.y0.toFixed(2), g.n || 0])));
  const e = P.at(P.L); out.push('end ' + [e.x, e.y, e.z].map((v) => v.toFixed(2)) + ' ground ' + groundAt(e.x, e.z, e.y).toFixed(2) + ' surfY ' + surfY(e.x, e.z).toFixed(2) + ' H0 ' + H0(e.x, e.z).toFixed(2));
  for (const t of [194.5, 195]) { QC.pose(t); const h = hero.root.position; const s = P.sAt(t - SH[9]); const g = P.seg(s);
    out.push(t + ' s ' + s.toFixed(1) + ' seg ' + g.t + ' hero ' + [h.x, h.y, h.z].map((v) => v.toFixed(2)) + ' ground ' + groundAt(h.x, h.z, h.y).toFixed(2) + ' mesh ' + meshY(h.x, h.z).toFixed(2) + ' H0 ' + H0(h.x, h.z).toFixed(2)); }
  return out.join('\n'); };
window.META = { END: DUR };
window.DBG = window.DBG || {};
window.renderAt = (t) => { bloom.enabled = !window.DBG.nobloom; grade.uniforms.uT.value = t; SHOT(t); window.FX && window.FX.apply(t, grade.uniforms, bloom, renderer, base.camera); composer.render(); return renderer.domElement.toDataURL('image/jpeg', 0.95); };
window.FX = await setupFX(P);
window.READY = true;
</script></body></html>
