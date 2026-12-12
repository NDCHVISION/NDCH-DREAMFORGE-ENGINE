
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
  const at = (P.get('at') || 'doors:0.3').split(':'); const R = { huayna: R_HUAYNA, river: R_RIVER, trail: R_GATE_TRAIL, doors: R_DOORS, inti: R_INTI, terrace: R_TERRACE(3) }[at[0]];
  const s = +at[1] * R.L, gait = at[0] === 'huayna' || at[0] === 'river' || at[0] === 'inti' ? 'climb' : 'walk';
  along(t, 0, 1e9, R, gait, s, s + 1e6 * 0, false, false); hero.root.position.copy(R.at(s)); hero.root.rotation.y = R.heading(s);
  pose({ [GAIT[gait][0]]: [1, t] });
  MIST = +(P.get('mist') || 0);
  world(t);
  const c = n('cam', null), l = n('look', null);
  if (c && l) cam(c, l, +(P.get('fov') || 40)); else relCam(n('rel', [1.5, 1.4, -4.5]), n('rl', [0, 1.2, 4]), +(P.get('fov') || 40));
}

// ---------------- the film: 15 shots on the treatment's timings (snap to the real song map once it lands) ----------------
const SPD = { walk: 1.3, climb: 1.2, jog: 2.8 };
// put him at distance d on route R in a gait (phase locked to distance, so feet never skate)
let CUR = null;
function go(R, d, gait, back = false) { d = clamp(d, 0, R.L); CUR = { R, d }; const p = R.at(d); let h = R.heading(d); if (back) h += Math.PI; const [clip, stride] = GAIT[gait];
  // on a steep path a flat walk or run cycle puts the downhill foot into the ground: lift him by part of the grade
  hero.root.position.copy(p); hero.root.rotation.y = h; pose({ [clip]: [1, d / stride * CL[clip].duration] });
  if (gait !== 'climb') {   // settle him so the lower foot rests on the slope (a root-height foot plant)
    hero.root.updateMatrixWorld(true); let m = 1e9; for (const f of FEET) { const q = f.getWorldPosition(V3(0, 0, 0)); m = Math.min(m, q.y - (surfY(q.x, q.z) + 0.1)); }
    hero.root.position.y -= clamp(m, -0.3, 0.3); }
  else hero.root.position.y += 0.07;   // the stair clip's heel dips a few centimetres below the tread: sit it on the stone
  return p; }
const FEET = []; hero.root.traverse((o) => { if (o.isBone && /(Left|Right)Foot$/.test(o.name)) FEET.push(o); });
// arrive and stop: the last stride hands over to the standing pose across half a second
function arrive(t, tStop, R, gait, mv) { const [clip, stride] = GAIT[gait]; const ph = R.L / stride * CL[clip].duration, w = sstep(0, 0.5, t - tStop);
  CUR = { R, d: R.L }; hero.root.position.copy(R.at(R.L)); hero.root.rotation.y = R.heading(R.L); pose({ [clip]: [1 - w, ph], [mv]: [w, t - tStop] }); }
// beat and bar phase from the song's real beats (falls back to the grid)
const lastIdx = (A, t) => { let lo = 0, hi = A.length - 1; if (!A.length || t < A[0]) return -1; while (lo < hi) { const m = (lo + hi + 1) >> 1; if (A[m] <= t) lo = m; else hi = m - 1; } return lo; };
const phase = (A, t, L) => { const i = lastIdx(A, t); if (i < 0) return 0; const nx = A[i + 1] ?? A[i] + L; return clamp01((t - A[i]) / (nx - A[i])); };
const bt = (t) => phase(MAP.beats, t, BEAT), barK = (t) => phase(MAP.down, t, BAR), beatN = (t) => lastIdx(MAP.beats, t);
// shot starts on the song's sections (FREQ 005 take 1, 4:40.6, 123.2 BPM): see prep/songmap.json
const SH = [0, 15.4, 30.04, 43.68, 59.27, 82.65, 96.29, 104.09, 121.63, 137.22, 158.65, 173.26, 190.8, 206.39, 225.88, 245.36, 265.8, 272.6, DUR];
const RIV_A = R_RIVER.L * 0.42;                     // where shot 1 starts on the river stair (shot 15 ends here: the loop seam)
function riverClimb(tt) { return go(R_RIVER, RIV_A + tt * SPD.climb, 'climb'); }
const R_GATE_IN = (() => { const fx = Math.sin(GROT), fz = Math.cos(GROT); // outside the gate -> through it
  return groundRoute([[GATE.x - fx * 26, GATE.z - fz * 26], [GATE.x - fx * 12, GATE.z - fz * 12], [GATE.x, GATE.z], [GATE.x + fx * 6, GATE.z + fz * 6]], 0.02); })();
const SUN_DIR = () => TOD_CUR.sun.clone().normalize();
function pulseRings(t, on) { const p = hero.root.position; rings.forEach((r, i) => { const k = (bt(t) + i / RING_N) % 1; r.position.set(p.x, p.y + 0.06, p.z); r.scale.setScalar(0.5 + k * 60); r.material.opacity = on * (1 - k) * 0.85; }); }
function film(t) {
  let i = 0; while (i < SH.length - 2 && t >= SH[i + 1]) i++; const t0 = SH[i], t1 = SH[i + 1], k = (t - t0) / (t1 - t0), lt = t - t0;
  MIST = 0; cloudBand.visible = false; pulseRings(t, 0); let tint = null; const U = () => grade.uniforms;
  const hit = (n) => Math.pow(1 - bt(t), 6) * (beatN(t) % 4 === 0 ? 1 : 0.35) * n;
  switch (i) {
    case 0: case 17: { // moonlit stair in cloud, low side track; the last shot runs into the first (loop seam)
      setTOD('night'); MIST = 0.35; riverClimb(i === 0 ? lt : t - DUR); world(t); relCam([-2.2, 1.4, -1.6], [0, 1.0, 0.3], 44); break; }
    case 1: { setTOD('night'); riverClimb(SH[1] + lt); world(t); const p = hero.root.position, e = sstep(0, 1, k);           // crane up and away
      cam([p.x + 20 + 70 * e, p.y + 8 + 80 * e, p.z + 30 + 40 * e], [p.x, p.y + lerp(1, -30, e), p.z], lerp(30, 45, e)); break; }
    case 2: { setTOD('night', 'blue', k * 0.6); MIST = 0.2; riverClimb(SH[2] + lt); world(t);                                  // kick enters: close, rising with him
      relCam([1.2, lerp(0.6, 1.8, k), lerp(2.8, 2.0, k)], [0, lerp(0.4, 1.2, k), -0.5], 38); break; }
    case 3: { setTOD('blue'); go(R_GATE_IN, Math.min(R_GATE_IN.L * 0.85, R_GATE_IN.L * 0.85 - (t1 - t0) * SPD.walk + lt * SPD.walk), 'walk'); world(t);                // Sun Gate at blue hour
      relCam([0.4, 2.0, lerp(-4.6, -2.8, k)], [0, 1.0, 12], 48); break; }
    case 4: { // sunrise: through the gate to the edge of the pass, he stops and takes in the sanctuary as the sun clears the ridge
      setTOD('blue', 'sunrise', sstep(0, 0.35, k)); const d0 = R_GATE_IN.L * 0.85, walkT = (R_GATE_IN.L - d0) / SPD.walk;
      if (lt < walkT) go(R_GATE_IN, d0 + lt * SPD.walk, 'walk'); else arrive(lt, walkT, R_GATE_IN, 'walk', 'idle'); world(t);
      if (k < 0.5) relCam([0.7, 3.2, -4.5], [0, -5, 20], 50); else relCam([-0.9, 0.9, 4.2], [0, 1.3, 0], 38); tint = [1.07, 1.0, 0.9]; break; }
    case 5: { setTOD('sunrise', 'day', k * 0.5); const ti = 3 + Math.floor(lt / (BAR * 2)) % 6, R = R_TERRACE(ti);           // terraces, one per two bars
      go(R, 6 + (lt % (BAR * 2)) * SPD.jog, 'jog'); world(t); relCam([-5, 0.2, 7], [0, 1.2, 0], 34); break; }
    case 6: { setTOD('day'); go(R_DOORS, 4 + lt * SPD.walk * 1.1, 'walk'); world(t); relCam([0, 1.5, 4.2], [0, 1.3, 0], 36); break; }  // doorways
    case 7: { // DROP 1: gold rings roll across the terraces from his steps, the doorways fold into a kaleidoscope
      setTOD('day'); const R = R_TERRACE(4); go(R, 4 + lt * SPD.jog * 0.8, 'jog'); pulseRings(t, 1); world(t);
      const a = lt * 0.22; const p = hero.root.position; cam([p.x + 9 + Math.sin(a) * 4, p.y + 4, p.z + Math.cos(a) * 9], [p.x, p.y + 1, p.z], 42);
      U().uKaleido.value = 0.3 + 0.25 * Math.sin(barK(t) * 6.283); U().uWarp.value = 0.2; U().uImpact.value = hit(1);
      tint = [[1.1, 0.95, 0.75], [0.9, 1.0, 1.12], [1.12, 0.88, 1.05]][Math.floor(lt / (BAR * 2)) % 3]; bloom.strength = 0.85; break; }
    case 8: { setTOD('day'); const climbT = R_INTI.L / SPD.climb;                                                              // Intihuatana
      if (lt < climbT) go(R_INTI, lt * SPD.climb, 'climb'); else arrive(lt, climbT, R_INTI, 'climb', 'ready'); world(t);
      const p = hero.root.position, a = lt * 0.12; cam([p.x + Math.sin(a) * 5, p.y + 1.0, p.z + Math.cos(a) * 5], [p.x, p.y + 1.0, p.z], 36); break; }
    case 9: { setTOD('day'); go(R_HUAYNA, lt * SPD.climb, 'climb'); world(t);                                                // Huayna Picchu: the stair begins
      if (k < 0.5) relCam([0.5, -0.2, 6], [0, 2.2, -2], 42); else relCam([1.4, 1.7, -3.6], [0, 1.2, 5], 50); break; }
    case 10: { setTOD('day'); go(R_HUAYNA, (SH[10] - SH[9] + lt) * SPD.climb, 'climb'); world(t);                            // higher: the drop on one side
      relCam([1.0, 2.0, -4.0], [0, 1.1, 1.5], 46); break; }
    case 11: { setTOD('day'); cloudBand.visible = true; MIST = 0.25; go(R_HUAYNA, (SH[11] - SH[9] + lt) * SPD.climb, 'climb'); world(t);  // into the cloud
      relCam([1.0, 1.4, -3.4], [0, 1.2, 0.5], 44); break; }
    case 12: { // DROP 2: above the cloud line, rings roll out over the cloud sea, kaleidoscope on the bars
      setTOD('day'); cloudBand.visible = true; go(R_HUAYNA, Math.min(R_HUAYNA.L - 2, (SH[12] - SH[9] + lt) * SPD.climb), 'climb'); pulseRings(t, 1); world(t);
      const p = hero.root.position, a = lt * 0.25; cam([p.x + Math.sin(a) * 7, p.y + 2.5, p.z + Math.cos(a) * 7], [p.x, p.y + 1.2, p.z], 44);
      U().uKaleido.value = 0.35 + 0.25 * Math.sin(barK(t) * 6.283); U().uWarp.value = 0.25; U().uImpact.value = hit(1);
      tint = [[1.1, 0.95, 0.75], [0.9, 1.0, 1.12], [1.12, 0.88, 1.05]][Math.floor(lt / (BAR * 2)) % 3]; bloom.strength = 0.9; break; }
    case 13: { setTOD('day'); cloudBand.visible = true; const p = SUMMIT, h = R_HUAYNA.heading(R_HUAYNA.L); { const w = sstep(0.55, 0.6, k); CUR = { R: R_HUAYNA, d: R_HUAYNA.L }; hero.root.position.copy(p); hero.root.rotation.y = h; pose({ idle: [1 - w, lt], ready: [w, lt] }); } world(t);  // summit
      if (k < 0.55) cam([p.x - 80, p.y + 25, p.z + 90], [p.x, p.y - 2, p.z], 40); else relCam([0.8, 1.1, 3.4], [0, 1.5, 0], 38); break; }
    case 14: { setTOD('day', 'dusk', k * 0.4); const m = Math.floor(lt / (BAR * 2)) % 4, mt = lt % (BAR * 2);                 // descent montage, cut every two bars
      if (m === 0) { go(R_HUAYNA, R_HUAYNA.L * 0.7 - mt * SPD.climb, 'climb', true); world(t); relCam([0, 0.4, 3], [0, 1, -3], 40); }
      else if (m === 1) { go(R_TERRACE(6), 8 + mt * SPD.jog, 'jog'); world(t); relCam([-5, 0.2, 7], [0, 1.2, 0], 34); }
      else if (m === 2) { go(R_DOORS, R_DOORS.L * 0.8 - mt * SPD.walk, 'walk', true); world(t); relCam([0, 1.5, -3.6], [0, 1.4, 0], 36); }
      else { go(R_HUAYNA, R_HUAYNA.L * 0.3 - mt * SPD.climb, 'climb', true); world(t); relCam([0.6, 2.2, -3], [0, 1.0, 1], 44); } break; }
    case 15: { // dusk on the terraces with the llamas; the last drop rolls gold rings across them
      setTOD('dusk'); go(R_TERRACE(5), 4 + lt * SPD.jog * 0.45, 'jog'); const dropOn = t >= 259.0 ? 1 : 0; pulseRings(t, dropOn); world(t);
      relCam([-4, 3.5, -7], [0, 1.0, 1.5], 44); if (dropOn) { U().uKaleido.value = 0.2; U().uImpact.value = hit(0.8); bloom.strength = 0.8; } break; }
    case 16: { setTOD('dusk', 'night', sstep(0, 0.7, k)); MIST = 0.2 * k; riverClimb(t - DUR); world(t); relCam([-2.6, 1.6, -2], [0, 1.0, 0.4], 42); break; }
  }
  if (tint) grade.uniforms.uTint.value.set(...tint);
}
const SHOT = { view: shotView, film }[MODE] || shotView;
// pre-render gate (freq/circuit/qc_circuit.mjs): his day, the shots, and the ground he stands on (route steps included)
const _stand = stand; stand = (t, t0, p, h, mv) => { CUR = null; let best = 1e9; for (const R of [R_HUAYNA, R_INTI, R_RIVER]) { const e = R.at(R.L); const d = Math.hypot(e.x - p.x, e.z - p.z); if (d < best && d < 1) { best = d; CUR = { R, d: R.L }; } } _stand(t, t0, p, h, mv); };
const routeY = (x, z) => { if (!CUR) return -1e9; let best = 1.2, y = -1e9; for (let dd = -2.5; dd <= 2.5; dd += 0.2) { const q = CUR.R.at(clamp(CUR.d + dd, 0, CUR.R.L)); const h = Math.hypot(q.x - x, q.z - z); if (h < best) { best = h; y = q.y; } } return y; };
window.QC = { hero: hero.root, start: 0, end: DUR, cam: () => cam0, height: [1.6, 2.0],
  pose: (t) => { SHOT(t); hero.mixer.update(0); },
  ground: (x, z) => Math.max(surfY(x, z), routeY(x, z)) + 0.1,
  shots: (() => { const o = []; SH.slice(0, -1).forEach((t0, i) => { const t1 = SH[i + 1];
      if (i === 5 || i === 14) for (let a = t0, n = 0; a < t1 - 1e-6; a += BAR * 2, n++) o.push({ name: `shot${i + 1}.${n}`, t0: a, t1: Math.min(t1, a + BAR * 2), cut: a > 0, aims: true });   // two-bar cuts
      else o.push({ name: 'shot' + (i + 1), t0, t1, cut: i > 0, aims: true }); }); return o; })(),
  reveals: {} };
window.META = { END: DUR };
window.DBG = window.DBG || {};
window.renderAt = (t) => { bloom.enabled = !window.DBG.nobloom; grade.uniforms.uT.value = t; SHOT(t); window.FX && window.FX.apply(t, grade.uniforms, bloom, renderer, base.camera); composer.render(); return renderer.domElement.toDataURL('image/jpeg', 0.95); };
window.FX = await setupFX(P);
window.READY = true;
</script></body></html>
