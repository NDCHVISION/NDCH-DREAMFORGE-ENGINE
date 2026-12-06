
// ================= timeline =================
const D = MAP.down, DUR = MAP.dur, BT = MAP.beats;
const lerp3 = (a, b, k) => a.map((v, i) => v + (b[i] - v) * k);
const lastOf = (arr, t) => { let v = -99; for (const b of arr) { if (b <= t + 1e-4) v = b; else break; } return v; };
const cam = (p, l, f) => { camT.position.set(...p); camT.lookAt(...l); camT.fov = f; camT.updateProjectionMatrix(); };
const HR = hero.root;
function world(t, px, py, pz, inside) {
  base.scene = T; base.camera = camT; renderer.toneMappingExposure = DAWN ? 0.8 : inside ? 1.6 : 1.9;
  const low = env(t, 'low'); bloom.strength = 0.6 + 0.3 * low; bloom.threshold = 0.72; bloom.radius = 0.5;
  grade.uniforms.uTint.value.set(1.04, 0.98, 0.94); grade.uniforms.uKaleido.value = 0; grade.uniforms.uWarp.value = 0; grade.uniforms.uSpeed.value = 0; grade.uniforms.uImpact.value = 0;
  skyMat.uniforms.uT.value = t; beamMat.uniforms.uT.value = t;
  for (const f of fires) { for (let i = 0; i < FPN; i++) { const [a, b, c] = f.seeds[i]; const k = (b + t * (1.2 + b)) % 1; f.pos.set([f.x + a * 0.35 * (1 - k), f.y + k * 1.1, f.z + c * 0.35 * (1 - k)], i * 3); } f.g.attributes.position.needsUpdate = true; if (f.L) f.L.intensity = 12 + 4 * Math.sin(t * 13 + f.x) + 3 * Math.sin(t * 7.3); }
  for (let i = 0; i < DN; i++) { const [x, y, z, s] = dSeed[i]; dPos.set([px + x + Math.sin(t * 0.3 + s * 9) * 0.4, py + y + Math.sin(t * 0.2 + s * 5) * 0.3, pz + z], i * 3); } dGeo.attributes.position.needsUpdate = true;
}
function shotStairs(t) {
  const n = Math.min(NS - 2, 2 * t / BEAT); const y = SH * n, z = -SD * n - 0.1; pose({ stairs: [1, t * CL.stairs.duration / BEAT] });
  HR.position.set(0, y, z); HR.rotation.y = Math.PI; world(t, 0, y, z, false);
  const bar = Math.floor(t / BAR), kb = t / BAR - bar, sh = ((bar % 4) + 4) % 4;
  if (t < D[1]) { const k = ease(t / D[1]); cam(lerp3([1.5, 1.2, z + 9], [0.8, y + 1.2, z + 4.5], k), lerp3([0, 9, -15], [0, y + 3, z - 8], k), 50 - 6 * k); } // the stair rising to the glowing door
  else if (sh === 0) cam([0.4, y + 0.4, z + 2.4], [0, y + 2.6, z - 6], 44);                 // at his heels
  else if (sh === 1) cam([0.5, y + 5.2, z - 3.2], [0, y + 0.9, z + 0.6], 42);                // ahead and above: the lit stair falling away behind him
  else if (sh === 2) cam([1.3, y - 0.2, z + 5.5], [0, y + 3.5, z - 10], 46);                 // low and behind: the whole climb to the door
  else cam([1.9, y + 1.3, z + 0.2], [0, y + 1.3, z - 1.2], 32);                              // tight profile
}
function shotHall(t) {
  const T1 = D[3] || 5.5, T2 = T1 + 1.0, T3 = D[5] || 9.2, T4 = T3 + 1.6; let z, w;
  if (t < T1) { z = 2 - 1.4 * t; pose({ walk: [1, t * CL.walk.duration / (BEAT * 2)] }); }
  else if (t < T2) { z = 2 - 1.4 * T1; const k = ease((t - T1) / (T2 - T1)); pose({ idle: [1 - k, 0.2], inspect: [k, 0.2] }); }
  else if (t < T3) { z = 2 - 1.4 * T1; pose({ inspect: [1, (t - T2) * 0.8] }); }
  else if (t < T4) { z = 2 - 1.4 * T1; pose({ stand: [1, (t - T3) * 1.7, 1] }); }
  else { z = 2 - 1.4 * T1 - 1.4 * (t - T4); pose({ walk: [1, t * CL.walk.duration / (BEAT * 2)] }); }
  HR.position.set(IX, 0, z); HR.rotation.y = Math.PI; world(t, IX, 0, z, true); window.__glyph.material.opacity = 0.5 + 0.5 * ease((t - T2) / 2);
  if (t < T1) cam([IX + 0.5, 0.9, z - 3.6], [IX, 1.5, z + 3], 40);                                                              // ahead of him, pillars sliding past
  else if (t < T3) cam([IX + 0.9, 0.35, z - 1.5], [IX, 0.1, z - 1.9], 42);                                                     // the glyph on the floor, his hand above it
  else if (t < T4) cam([IX + 0.3, 0.3, z - 1.8], [IX, 2.2, z], 44);
  else { const k = ease((t - T4) / (DUR - T4)); cam([IX + 0.3, 1.6, z + 2.6 + k], [IX, 2.2, -56], 34 - 4 * k); }               // behind: the golden door at the end of the hall
}
function shotSanctum(t) { // 25.7 s across two drops: rings turn, the oculus pours light, the geometry opens
  const ld = lastOf(D, t), lb = lastOf(BT, t), pd = Math.exp(-(t - ld) / 0.22), pb = Math.exp(-(t - lb) / 0.12);
  const P1 = 12.8, P2 = 14.66, P3 = 23.8; let fxk;
  if (t < P1 || (t >= P2 && t < P3)) pose({ shadow: [1, t * CL.shadow.duration / (BEAT * (t < P1 ? 8 : 6))] }); else pose({ guard: [1, t * 0.5] });
  HR.position.set(IX, 0.4, SZ); HR.rotation.y = Math.PI * 0.85; world(t, IX, 0.4, SZ, true);
  const spin = t < P1 ? 0.25 : t < P2 ? 0.05 : 0.6; SR.forEach((m, i) => { m.rotation.set(Math.PI / 2 + Math.sin(t * 0.3 + i) * (t < P2 ? 0.3 : 0.9), t * spin * (i % 2 ? 1 : -1) * (1 + i * 0.3), Math.cos(t * 0.2 + i) * 0.4); m.scale.setScalar(1 + 0.05 * pd + (t > P2 ? 0.15 * Math.sin(t + i) : 0)); });
  GR.forEach((m, i) => { m.rotation.copy(SR[i].rotation); m.scale.copy(SR[i].scale); });
  geoMat.opacity = (t < P2 ? 0.15 : 0.45) * (0.4 + 0.6 * pb); shells.forEach((m, i) => { m.rotation.set(t * 0.3 * (i + 1), t * 0.4, 0); m.scale.setScalar(1 + 0.15 * pb); });
  beamMat.uniforms.uGain.value = 1.2 + 1.2 * pd + (t > P3 ? 6 * ease((t - P3) / (DUR - P3)) : 0); sanL.intensity = 30 + 30 * pd;
  const seg = Math.floor(t / (BAR * 2)) % 3, a = [0.4, 2.4, 4.2][seg] + (t % (BAR * 2)) * 0.22, r = [5.5, 3.4, 9][seg];
  if (t > P3) { const k = ease((t - P3) / (DUR - P3)); cam([IX + Math.sin(a) * (4 - 2 * k), 1 + 6 * k, SZ + Math.cos(a) * (4 - 2 * k)], [IX, 1.4 + 6 * k, SZ], 44 + 20 * k); } // rise into the oculus light
  else cam([IX + Math.sin(a) * r, [0.6, 1.5, 3.2][seg], SZ + Math.cos(a) * r], [IX, 1.3, SZ], 40 - 6 * pd);
  grade.uniforms.uKaleido.value = t < P1 ? ease((t - 1) / 3) * 0.45 : t < P2 ? 0.1 : 0.85; grade.uniforms.uWarp.value = (t < P2 ? 0.2 : 0.5) * (0.6 + 0.4 * pb);
  grade.uniforms.uImpact.value = (t - ld < 2 / 24 && Math.round(ld / BAR) % 2 === 0 && t > 0.1) ? 1 : 0.35 * pb; grade.uniforms.uSpeed.value = 0.5 * pd;
  grade.uniforms.uTint.value.set(...[[1.12, 0.96, 0.76], [1.08, 0.82, 1.06], [0.86, 1.0, 1.12]][Math.floor(t / (BAR * 4)) % 3]);
}
function shotExit(t) { // dawn: he walks out of the doorway onto the stair head; the desert lit gold below
  const z0 = -NS * SD - 3.4, z = z0 + 1.3 * t, y = NS * SH; pose({ walk: [1, t * CL.walk.duration / (BEAT * 2)] }); HR.position.set(0, y, Math.min(z, -NS * SD + 0.6)); HR.rotation.y = 0; world(t, 0, y, z, false);
  const k = ease(t / DUR); cam(lerp3([0.5, y + 0.9, z0 + 7], [0.7, y + 0.6, z0 + 9], k), [0, y + 2.0, z0], 40 - 4 * k); bloom.strength = 0.35;
}
const SHOT = { stairs: shotStairs, hall: shotHall, sanctum: shotSanctum, exit: shotExit }[MODE];
window.META = { CUT: 99, END: DUR };
window.DBG = window.DBG || {};
window.renderAt = (t) => { bloom.enabled = !window.DBG.nobloom; grade.uniforms.uT.value = t; SHOT(t); window.FX && window.FX.apply(t, grade.uniforms, bloom, renderer, base.camera); composer.render(); return renderer.domElement.toDataURL('image/jpeg', 0.95); };
window.FX = await setupFX(P);
window.READY = true;
</script></body></html>
