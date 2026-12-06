
// ================= timeline =================
const D = MAP.down, DUR = MAP.dur, BT = MAP.beats;
const lerp3 = (a, b, k) => a.map((v, i) => v + (b[i] - v) * k);
const lastOf = (arr, t) => { let v = -99; for (const b of arr) { if (b <= t + 1e-4) v = b; else break; } return v; };
const cam = (p, l, f) => { if (DUNES) p = [p[0], Math.max(p[1], groundY(p[0], p[2]) + 0.6), p[2]]; camM.position.set(...p); camM.lookAt(...l); camM.fov = f; camM.updateProjectionMatrix(); };
function world(t, px, py, pz) {
  base.scene = M; base.camera = camM; renderer.toneMappingExposure = DAWN ? 0.95 : 1.8;
  const low = env(t, 'low'); bloom.strength = (DAWN ? 0.45 : 0.6) + 0.3 * low; bloom.threshold = 0.75; bloom.radius = 0.5;
  grade.uniforms.uTint.value.set(...(DAWN ? [1.05, 1.0, 0.94] : [0.95, 0.95, 1.08])); grade.uniforms.uKaleido.value = 0; grade.uniforms.uWarp.value = 0; grade.uniforms.uSpeed.value = 0; grade.uniforms.uImpact.value = 0;
  skyMat.uniforms.uT.value = t; if (window.__shafts) window.__shafts.uniforms.uT.value = t; skyMat.uniforms.uMet.value = MODE === 'desert' || MODE === 'climb' ? 1 : 0; skyMat.uniforms.uFlash.value = 0; flashL.intensity = 0; bolts.forEach((b) => (b.visible = false));
  for (let i = 0; i < DN; i++) { const [x, y, z, s] = dSeed[i]; dPos.set([px + x + (DAWN ? t * 1.2 : 0) % 30 + Math.sin(t * 0.4 + s * 9) * 0.5, py + y + Math.sin(t * 0.3 + s * 5) * 0.3, pz + z], i * 3); }
  dGeo.attributes.position.needsUpdate = true;
  if (STORM) { for (let i = 0; i < RN; i++) { const [x, y0, z, sp] = rSeed[i]; const y = ((y0 - t * 18 * sp) % 14 + 14) % 14; rPos.set([px + x, py + y, pz + z, px + x - 0.05, py + y + 0.5, pz + z], i * 6); } rGeo.attributes.position.needsUpdate = true; }
}
const HR = hero.root;
function shotClimb(t) {
  const T0 = 2.2, CY = CL.ledge.duration; let x = 0, y = 0, z, rot = Math.PI;
  if (t < T0) { z = WALL_Z + 0.55 + 4.6 * (T0 - t); pose({ run: [1, t * CL.run.duration / BEAT] }); }
  else { const u = t - T0, i = Math.min(NSTEP - 1, Math.floor(u / CY)), cu = u - i * CY;
    if (u < NSTEP * CY) { y = i * STEP_H; z = WALL_Z - i * STEP_D + 0.02; pose({ ledge: [1, cu, 1] }); }
    else { y = TOP; z = WALL_Z - (NSTEP - 1) * STEP_D - 0.9; pose({ idle: [1, u - NSTEP * CY] }); } }
  HR.position.set(x, y, z); HR.rotation.y = rot; world(t, 0, y, z);
  const hy = HR.position.y;
  if (t < T0) { const k = t / T0; cam([3.5 - 1.2 * k, 0.6, z + 4.5], [0, 2.5, WALL_Z - 4], 46); }
  else if (t < T0 + 3.83) { cam([1.6, 0.4, WALL_Z + 3.4], [0, hy + 1.8, WALL_Z - 0.4], 44); }        // from the canyon floor, looking up the wall
  else if (t < T0 + 7.66) { const k = (t - T0 - 3.83) / 3.83; cam([4.4, hy + 1.2 + k, WALL_Z - 0.6], [0, hy + 1.4, WALL_Z - 1.4], 36); } // side: the stepped face, the stars beyond
  else if (t < T0 + 11.5) { cam([0.6, TOP + 1.7, WALL_Z - STEP_D * 3 - 2.0], [0, hy + 0.2, WALL_Z + 12], 50); } // from above: he pulls up toward us
  else { const k = ease((t - T0 - 11.5) / Math.max(0.5, DUR - T0 - 11.5)); cam(lerp3([0.8, TOP + 0.5, z - 3], [0.6, TOP + 0.9, z - 4.2], k), [0, TOP + 1.6, z], 40 - 4 * k); } // he stands on the rim, the sky behind
}
function shotDesert(t) {
  const z = WALL_Z - 10; const T1 = 1.0, T2 = T1 + 2.6;
  if (t < T1) pose({ idle: [1, t] }); else if (t < T2) pose({ kneel: [1, (t - T1) * CL.kneel.duration / (T2 - T1), 1] }); else pose({ inspect: [1, (t - T2) * 0.6] });
  HR.position.set(0, TOP, z); HR.rotation.y = 0; world(t, 0, TOP, z);
  if (t < D[3]) { const k = t / D[3]; cam([-4 + 1.5 * k, TOP + 1.8, z - 6], [0, TOP + 1.4, z + 4], 40); }
  else if (t < D[6]) { cam([0.5, TOP + 0.6, z - 2.4], [0.1, TOP + 1.7, z + 12], 46); }   // low behind him: meteors over the canyon
  else { const k = ease((t - D[6]) / (DUR - D[6])); cam([1.8 - 0.4 * k, TOP + 0.9, z + 0.6], [0, TOP + 0.9, z], 36 - 4 * k); } // profile, still
}
function shotStorm(t) {
  const z = WALL_Z - 6; pose({ shadow: [1, t * CL.shadow.duration / (BEAT * 8)] }); HR.position.set(0, TOP, z); HR.rotation.y = 0.4; world(t, 0, TOP, z);
  const ld = lastOf(D, t), lb = lastOf(BT, t); const fl = Math.max(0, 1 - (t - ld) / 0.25); const fb = Math.max(0, 1 - (t - lb) / 0.12) * 0.35;
  const bi = ((Math.round(ld / BAR) % 4) + 4) % 4; bolts.forEach((b, i) => (b.visible = i === bi && t - ld < 0.18));
  skyMat.uniforms.uFlash.value = Math.max(fl, fb); flashL.intensity = 260 * Math.max(fl, fb); bloom.strength += 0.3 * fl; skyMat.uniforms.uFlash.value *= 0.6;
  const bar = Math.floor(t / BAR), kb = t / BAR - bar, a = [0.6, 2.3, 3.9, 5.2][((bar % 4) + 4) % 4] + kb * 0.5, r = [3.2, 2.2, 4.2, 1.8][((bar % 4) + 4) % 4];
  cam([Math.sin(a) * r, TOP + [0.5, 1.4, 0.4, 1.6][((bar % 4) + 4) % 4], z + Math.cos(a) * r], [0, TOP + 1.3, z], 38);
}
function shotDuneWalk(t) {
  const z = -4 - 1.4 * t, x = 0.6 * Math.sin(t * 0.2); pose({ walk: [1, t * CL.walk.duration / (BEAT * 2)] }); HR.position.set(x, groundY(x, z), z); HR.rotation.y = Math.PI; world(t, x, groundY(x, z), z);
  const y = groundY(x, z);
  if (t < D[3]) { const k = t / D[3]; cam([x + 6 - k, y + 1.2, z + 1], [x, y + 1.2, z - 2], 36); }           // side: his long shadow across the ripples
  else if (t < D[6]) { cam([x + 0.6, y + 0.4, z + 3.2], [x, y + 1.6, z - 20], 44); }                        // behind and low: walking into the sun
  else { const k = ease((t - D[6]) / (DUR - D[6])); cam(lerp3([x - 8, y + 4, z + 8], [x - 14, y + 9, z + 14], k), [x, y + 1, z - 6], 40); } // wide: one figure on the dunes
}
function shotDuneRun(t) {
  const z = -30 - 7 * t, x = 0.8 * Math.sin(t * 0.3), y = groundY(x, z); pose({ sprint: [1, t * CL.sprint.duration / BEAT] }); HR.position.set(x, y, z); HR.rotation.y = Math.PI; world(t, x, y, z);
  const s = window.FX ? window.FX.song(t) : t, bar = Math.floor((s - 0.938) / BAR), kb = (s - 0.938) / BAR - bar, shot = ((bar % 4) + 4) % 4;
  if (shot === 0) cam([x + 0.4, y + 0.4, z - 3.8 + kb], [x, y + 1.2, z], 36);
  else if (shot === 1) cam([x + 5, y + 1, z + 1 - 2 * kb], [x, y + 1.1, z], 32);
  else if (shot === 2) cam([x + 0.2, y + 0.3, z + 2.6], [x, y + 1.6, z - 12], 44);
  else cam([x - 3, y + 6 - 2 * kb, z + 4], [x, y + 0.8, z - 2], 42);
}
const SHOT = { climb: shotClimb, desert: shotDesert, storm: shotStorm, dunewalk: shotDuneWalk, dunerun: shotDuneRun }[MODE];
window.META = { CUT: 99, END: DUR };
window.DBG = window.DBG || {};
window.renderAt = (t) => { bloom.enabled = !window.DBG.nobloom; grade.uniforms.uT.value = t; SHOT(t); window.FX && window.FX.apply(t, grade.uniforms, bloom, renderer, base.camera); composer.render(); return renderer.domElement.toDataURL('image/jpeg', 0.95); };
window.FX = await setupFX(P);
window.READY = true;
</script></body></html>
