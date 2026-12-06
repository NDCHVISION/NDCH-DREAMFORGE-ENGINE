
// ================= timeline =================
const D = MAP.down, DUR = MAP.dur, BT = MAP.beats;
const lerp3 = (a, b, k) => a.map((v, i) => v + (b[i] - v) * k);
const lastOf = (arr, t) => { let v = -99; for (const b of arr) { if (b <= t + 1e-4) v = b; else break; } return v; };
function world(t, px, pz) {
  base.scene = F; base.camera = camF; renderer.toneMappingExposure = 1.6;
  const low = env(t, 'low'); bloom.strength = 0.6 + 0.3 * low; bloom.threshold = 0.7; bloom.radius = 0.5;
  grade.uniforms.uTint.value.set(0.9, 1.0, 1.04); grade.uniforms.uKaleido.value = 0; grade.uniforms.uWarp.value = 0; grade.uniforms.uSpeed.value = 0; grade.uniforms.uImpact.value = 0;
  skyMat.uniforms.uT.value = t; mistMat.uniforms.uT.value = t; glow.position.z = pz - 150; shaftMat.uniforms.uT.value = t; shaftMat.uniforms.uGain.value = 1 + 0.5 * low;
  for (let i = 0; i < FN; i++) { const [x, y, z, s] = ffSeed[i]; ffPos.set([px + x + Math.sin(t * 0.7 + s * 20) * 0.6, y + Math.sin(t * 1.1 + s * 9) * 0.3, pz + z + Math.cos(t * 0.5 + s * 13) * 0.6], i * 3); }
  ffGeo.attributes.position.needsUpdate = true; flies.material.opacity = 0.55 + 0.4 * Math.abs(Math.sin(t * 2.3));
}
const cam = (p, l, f) => { camF.position.set(...p); camF.lookAt(...l); camF.fov = f; camF.updateProjectionMatrix(); };
const WALK = (t) => t * CL.walk.duration / (BEAT * 2);
function shotIntro(t) {
  const H = hero.root; const T1 = D[3] || 6.44, T2 = D[4] || 8.27, T3 = D[7] || 13.77, T4 = D[8] || 15.6;
  const Z0 = KZ + 0.5, V = 1.4; let z = Z0, y;
  if (t < T1) { z = Z0 + V * (T1 - t); pose({ walk: [1, WALK(t)] }); }
  else if (t < T2) { const k = ease((t - T1) / (T2 - T1)); pose({ idle: [1 - k, 0.3], inspect: [k, 0.15] }); }
  else if (t < T3) { pose({ inspect: [1, (t - T2) * 0.9] }); }
  else if (t < T4) { pose({ stand: [1, (t - T3) * 1.5, 1] }); }
  else pose({ idle: [1, t - T4] });
  H.position.set(0, gy(0, z), z); H.rotation.y = Math.PI; world(t, 0, z);
  if (t < D[1]) { const k = ease((t + 1) / (D[1] + 1)); cam(lerp3([1.0, 5.5, z - 9], [0.6, 1.0, z - 4.4], k), lerp3([0, 1.6, z + 12], [0, 1.1, z], k), 44 - 6 * k); }
  else if (t < T1) { const k = (t - D[1]) / (T1 - D[1]); cam([0.5, 0.75, z - 3.6 + 0.4 * k], [0, 1.25, z + 2], 36); }
  else if (t < T2) { cam([1.6, 0.55, z - 1.6], [0, 0.6, z - 0.3], 38); }
  else if (t < (T2 + T3) / 2) { cam([0.5, 0.22, z - 1.25], [0.05, 0.05, z - 1.6], 40); } // ground level: his hand above the prints
  else if (t < T3) { const k = (t - (T2 + T3) / 2) / (T3 - (T2 + T3) / 2); const a = 2.2 + k * 0.8; cam([Math.sin(a) * 2.2, 0.9, z + Math.cos(a) * 2.2], [0, 0.8, z], 36); }
  else if (t < T4) { const k = ease((t - T3) / (T4 - T3)); cam([0.5, 0.3, z - 1.9], [0, 0.7 + 0.9 * k, z + 0.4], 50); } // low, looking up as he rises against the canopy and the moon
  else { const k = ease((t - T4) / (DUR - T4)); cam([0.35, 1.7, z + 1.4 - 0.4 * k], [0.1, 1.4, z - 30], 34 - 4 * k); }
}
function shotMove(t) {
  const H = hero.root; const T1 = D[4] || 7.33, T2 = D[7] || 12.83;
  const Z0 = KZ + 0.5; const v = (s) => (s < 1 ? 1.4 + 2.6 * ease(s) : 4); // walk into a run
  let z = Z0 - (t < 1.5 ? 1.4 * t : 2.1 + 4 * (t - 1.5)); const stopZ = Z0 - (2.1 + 4 * (T2 - 1.5));
  if (t >= T2) { const k = ease((t - T2) / 0.7); z = stopZ - 1.2 * k; pose({ run: [1 - k, (t) * CL.run.duration / BEAT], idle: [k, t - T2] }); }
  else pose({ walk: [Math.max(0, 1 - t / 1.5), WALK(t)], run: [Math.min(1, t / 1.5), t * CL.run.duration / BEAT] });
  H.position.set(0, gy(0, z), z); H.rotation.y = Math.PI; world(t, 0, z);
  if (t < T1) { const k = t / T1; cam([4.2 - 0.6 * k, 1.1, z - 0.6], [0, 1.0, z - 0.2], 34); } // side track: trunks wipe the frame
  else if (t < T2) { const k = (t - T1) / (T2 - T1); cam(lerp3([0.3, 0.45, z + 2.4], [0.2, 2.4, z + 3.2], ease(k)), [0, 1.0, z - 8], 40); }
  else { const k = ease((t - T2) / (DUR - T2)); cam([0.25, 1.55, z - 1.3 + 0.2 * k], [0, 1.55, z], 30 - 4 * k); } // he stops, listens: face-on, close
}
function shotSprint(t) {
  const H = hero.root; const z = -26 - 7 * t; pose({ sprint: [1, t * CL.sprint.duration / BEAT] });
  H.position.set(0, gy(0, z), z); H.rotation.y = Math.PI; world(t, 0, z);
  const s = window.FX ? window.FX.song(t) : t, bar = Math.floor((s - 0.938) / BAR), kb = (s - 0.938) / BAR - bar, shot = ((bar % 4) + 4) % 4;
  if (t > DUR - BAR) { const k = ease((t - (DUR - BAR)) / BAR); cam(lerp3([0.4, 0.8, z + 3], [0.2, 9, z + 10], k), lerp3([0, 1.2, z - 10], [0, 6, z - 60], k), 42); } // breaks out of the trees
  else if (shot === 0) cam([0.4, 0.4, z - 3.6 + 0.8 * kb], [0, 1.2, z], 36);           // low front: he charges out of the dark
  else if (shot === 1) cam([3.8, 1.0, z + 0.4 - 1.2 * kb], [0, 1.1, z], 34);            // side: trunks whip between us
  else if (shot === 2) cam([0.2, 0.3, z + 2.4], [0, 1.4, z - 6], 42);                   // at the heels
  else cam([0.6, 1.6, z - 1.4], [0, 1.5, z], 28);                                       // tight on the shoulders
  shaftMat.uniforms.uGain.value *= 1.4; grade.uniforms.uSpeed.value = Math.max(grade.uniforms.uSpeed.value, 0.15);
}
const SHOT = { intro: shotIntro, move: shotMove, sprint: shotSprint }[MODE];
window.META = { CUT: 99, END: DUR };
window.DBG = window.DBG || {};
window.renderAt = (t) => { bloom.enabled = !window.DBG.nobloom; grade.uniforms.uT.value = t; SHOT(t); window.FX && window.FX.apply(t, grade.uniforms, bloom, renderer, base.camera); composer.render(); return renderer.domElement.toDataURL('image/jpeg', 0.95); };
window.FX = await setupFX(P);
window.READY = true;
</script></body></html>
