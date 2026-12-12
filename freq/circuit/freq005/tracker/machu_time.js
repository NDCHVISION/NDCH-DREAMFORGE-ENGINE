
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
function go(R, d, gait, back = false) { d = clamp(d, 0, R.L); const p = R.at(d); let h = R.heading(d); if (back) h += Math.PI; const [clip, stride] = GAIT[gait];
  hero.root.position.copy(p); hero.root.rotation.y = h; pose({ [clip]: [1, d / stride * CL[clip].duration] }); return p; }
const bt = (t) => ((t % BEAT) + BEAT) % BEAT / BEAT, barK = (t) => ((t % BAR) + BAR) % BAR / BAR;
const SH = [0, 12, 20, 36, 52, 64, 76, 92, 104, 116, 132, 148, 164, 178, 185, DUR];
const RIV_A = R_RIVER.L * 0.42;                     // where shot 1 starts on the river stair (shot 15 ends here: the loop seam)
function riverClimb(tt) { return go(R_RIVER, RIV_A + tt * SPD.climb, 'climb'); }
const R_GATE_IN = (() => { const fx = Math.sin(GROT), fz = Math.cos(GROT); // outside the gate -> through it
  return groundRoute([[GATE.x - fx * 26, GATE.z - fz * 26], [GATE.x - fx * 12, GATE.z - fz * 12], [GATE.x, GATE.z], [GATE.x + fx * 6, GATE.z + fz * 6]], 0.02); })();
const SUN_DIR = () => TOD_CUR.sun.clone().normalize();
function pulseRings(t, on) { const p = hero.root.position; rings.forEach((r, i) => { const k = (bt(t) + i / RING_N) % 1; r.position.set(p.x, p.y + 0.06, p.z); r.scale.setScalar(0.5 + k * 60); r.material.opacity = on * (1 - k) * 0.85; }); }
function film(t) {
  let i = 0; while (i < SH.length - 2 && t >= SH[i + 1]) i++; const t0 = SH[i], t1 = SH[i + 1], k = (t - t0) / (t1 - t0), lt = t - t0;
  MIST = 0; cloudBand.visible = false; pulseRings(t, 0); let tint = null;
  switch (i) {
    case 0: case 14: { // moonlit stair in cloud: low side track (shot 15 runs into shot 1: same framing)
      setTOD('night'); MIST = 0.35; riverClimb(i === 0 ? lt : t - DUR); world(t);
      relCam([-2.6, 1.3, -1.2], [0, 1.0, 1.0], 40); break; }
    case 1: { setTOD('night'); riverClimb(12 + lt); world(t); const p = hero.root.position, e = sstep(0, 1, k);
      cam([p.x + 20 + 70 * e, p.y + 8 + 80 * e, p.z + 30 + 40 * e], [p.x, p.y + lerp(1, -30, e), p.z], lerp(30, 45, e)); break; }
    case 2: { setTOD('night', 'blue', k * 0.6); MIST = 0.2; riverClimb(20 + lt); world(t);
      relCam([1.2, lerp(0.6, 1.8, k), lerp(2.8, 2.0, k)], [0, lerp(0.4, 1.2, k), -0.5], 38); break; }
    case 3: { setTOD('blue'); go(R_GATE_IN, lerp(0, R_GATE_IN.L * 0.78, sstep(0, 0.9, k)), 'walk'); if (k > 0.9) stand(t, 0, hero.root.position, hero.root.rotation.y); world(t);
      relCam([0.8, 2.1, lerp(-4.2, -2.4, k)], [-0.3, 1.0, 12], 46); break; }
    case 4: { setTOD('blue', 'sunrise', sstep(0, 0.5, k)); go(R_GATE_TRAIL, lt * SPD.jog * 0.8, 'jog'); world(t);
      relCam([1.6, 2.6, -5.5], [0, -2, 25], 44); tint = [1.06, 1.0, 0.92]; break; }
    case 5: { setTOD('sunrise', 'day', k * 0.5); const ti = 3 + Math.floor(lt / BAR / 2) % 6, R = R_TERRACE(ti); go(R, ((lt % (BAR * 2)) / (BAR * 2)) * R.L * 0.6 + 6, 'jog'); world(t);
      relCam([-5, 0.2, 7], [0, 1.2, 0], 34); break; }
    case 6: { setTOD('day'); go(R_DOORS, 4 + lt * SPD.walk * 1.1, 'walk'); world(t); relCam([0, 1.5, 4.2 - 0.4 * Math.sin(lt * 0.3)], [0, 1.3, 0], 36); break; }
    case 7: { setTOD('day'); const climbT = R_INTI.L / SPD.climb; if (lt < climbT) go(R_INTI, lt * SPD.climb, 'climb'); else stand(t, climbT, R_INTI.at(R_INTI.L), R_INTI.heading(R_INTI.L) + 0.8, 'ready'); world(t);
      const p = hero.root.position, a = lt * 0.12; cam([p.x + Math.sin(a) * 5, p.y + 1.0, p.z + Math.cos(a) * 5], [p.x, p.y + 1.0, p.z], 36); break; }
    case 8: { setTOD('day'); go(R_HUAYNA, lt * SPD.climb, 'climb'); world(t); relCam([0.5, -0.2, 6], [0, 2.2, -2], 42); break; }
    case 9: { // the drop: above the cloud line, gold rings roll out from his steps, the doorways fold into a kaleidoscope
      setTOD('day'); cloudBand.visible = true; go(R_HUAYNA, R_HUAYNA.L * 0.55 + lt * SPD.climb, 'climb'); pulseRings(t, 1); world(t);
      const p = hero.root.position, a = lt * 0.25; cam([p.x + Math.sin(a) * 7, p.y + 2.5, p.z + Math.cos(a) * 7], [p.x, p.y + 1.2, p.z], 44);
      const U = grade.uniforms; U.uKaleido.value = 0.35 + 0.25 * Math.sin(barK(t) * 6.283); U.uWarp.value = 0.25; U.uImpact.value = Math.pow(1 - bt(t), 6) * (Math.floor(t / BEAT) % 4 === 0 ? 1 : 0.3);
      const hue = Math.floor(lt / (BAR * 2)) % 3; tint = [[1.1, 0.95, 0.75], [0.9, 1.0, 1.12], [1.12, 0.88, 1.05]][hue]; bloom.strength = 0.9; break; }
    case 10: { setTOD('day'); cloudBand.visible = true; const p = SUMMIT, h = R_HUAYNA.heading(R_HUAYNA.L); stand(t, t0, p, h, k < 0.6 ? 'idle' : 'ready'); world(t);
      if (k < 0.55) cam([p.x - 80, p.y + 25, p.z + 90], [p.x, p.y - 10, p.z], 35); else relCam([0.7, 1.7, -1.6], [0, 1.4, 6], 30); break; }
    case 11: { setTOD('day', 'dusk', k * 0.4); const m = Math.floor(lt / (BAR * 2)) % 4, mt = lt % (BAR * 2);   // montage, cut on the bar
      if (m === 0) { go(R_HUAYNA, R_HUAYNA.L * 0.7 - mt * SPD.climb, 'climb', true); world(t); relCam([0, 0.4, 3], [0, 1, -3], 40); }
      else if (m === 1) { go(R_TERRACE(6), 8 + mt * SPD.jog, 'jog'); world(t); relCam([-6, 1, 0.4], [0, 1, 0.4], 26); }
      else if (m === 2) { go(R_DOORS, R_DOORS.L * 0.8 - mt * SPD.walk, 'walk', true); world(t); relCam([0, 1.5, -3.6], [0, 1.4, 0], 36); }
      else { go(R_HUAYNA, R_HUAYNA.L * 0.3 - mt * SPD.climb, 'climb', true); world(t); relCam([2, 0.4, -2], [0, 1.3, 2], 34); } break; }
    case 12: { setTOD('dusk'); go(R_TERRACE(5), 4 + lt * SPD.jog * 0.75, 'jog'); world(t); relCam([-7, 5, -12], [0, 1, 16], 42); break; }
    case 13: { setTOD('dusk', 'night', sstep(0, 0.7, k)); MIST = 0.2 * k; riverClimb(t - DUR); world(t); relCam([-3, 1.8, -1.5], [0, 1.1, 1.5], 40);
      renderer.toneMappingExposure *= lerp(1, 0.85, sstep(0.7, 1, k)); break; }
  }
  if (tint) grade.uniforms.uTint.value.set(...tint);
}
const SHOT = { view: shotView, film }[MODE] || shotView;
window.META = { END: DUR };
window.DBG = window.DBG || {};
window.renderAt = (t) => { bloom.enabled = !window.DBG.nobloom; grade.uniforms.uT.value = t; SHOT(t); window.FX && window.FX.apply(t, grade.uniforms, bloom, renderer, base.camera); composer.render(); return renderer.domElement.toDataURL('image/jpeg', 0.95); };
window.FX = await setupFX(P);
window.READY = true;
</script></body></html>
