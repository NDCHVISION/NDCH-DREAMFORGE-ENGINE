// FREQ 005 beat layer (THE CIRCUIT). Same contract as freq/001_v2 and freq004 fx.js, but the bar grid comes from the
// song's own map instead of a fixed 130 BPM, and it runs before the song lands (look-test stills) on a synthetic grid.
//   fx=0..1     psychedelia: warp, kaleidoscope, palette turns every two bars, speed lines, impact frames on downbeats
//   punch=0..1  physical response only: camera kick + FOV punch + bloom swell on the kick
//   fxoff=s     song time = page time + fxoff (set to the render OFFSET)
//   tint=r,g,b  multiply the page grade; expo=k multiplies tone-mapping exposure
const ease = (x) => x < 0 ? 0 : x > 1 ? 1 : x * x * (3 - 2 * x);
export async function setupFX(P, SONG) {
  const fx = +(P.get('fx') || 0), punch = +(P.get('punch') || 0), off = +(P.get('fxoff') || 0);
  const num = (k, d) => (P.get(k) === null ? d : +P.get(k));
  const WC = num('warp', 0.12), KC = num('kal', 0);
  const tint = P.get('tint') ? P.get('tint').split(',').map(Number) : null, expo = +(P.get('expo') || 1);
  let S = null; try { const r = await fetch('./env_song.json'); if (r.ok) S = await r.json(); } catch (e) { S = null; }
  const BEAT = 60 / SONG.bpm, BAR0 = SONG.bar0, BARL = 4 * BEAT;
  if (!S) { // no song yet: an even grid at the treatment's tempo, flat bass (stills only, never a render)
    const beats = [], down = []; for (let s = BAR0; s < SONG.dur; s += BEAT) beats.push(+s.toFixed(4));
    for (let s = BAR0; s < SONG.dur; s += BARL) down.push(+s.toFixed(4));
    S = { beats, down, low: new Array(Math.ceil(SONG.dur * 24) + 1).fill(0.4), synthetic: true }; }
  const last = (arr, s) => { let v = -99; for (const b of arr) { if (b <= s + 1e-4) v = b; else break; } return v; };
  const lowAt = (s) => S.low[Math.min(S.low.length - 1, Math.max(0, Math.round(s * 24)))] || 0;
  const PAL = [[1.14, 0.98, 0.76], [1.12, 0.78, 1.1], [0.8, 1.02, 1.16], [1.18, 0.84, 0.7]];
  return {
    fx, punch, off, synthetic: !!S.synthetic, beats: S.beats, down: S.down,
    song: (t) => t + off,
    low: (t) => lowAt(t + off),
    lastBeat: (t) => last(S.beats, t + off) - off,
    apply(t, U, bloom, renderer, cam) {
      const s = t + off;
      const lb = last(S.beats, s), ld = last(S.down, s);
      const pb = Math.exp(-(s - lb) / 0.11), pd = Math.exp(-(s - ld) / 0.2);
      const low = lowAt(s);
      const bar = Math.floor((s - BAR0) / BARL);
      if (tint) U.uTint.value.set(U.uTint.value.x * tint[0], U.uTint.value.y * tint[1], U.uTint.value.z * tint[2]);
      if (expo !== 1) renderer.toneMappingExposure *= expo;
      if (punch > 0 && cam) {
        const k = punch * pb * Math.min(1, low * 1.6);
        cam.position.y -= 0.035 * k; cam.position.x += 0.02 * k * Math.sin(s * 37);
        cam.fov *= 1 - 0.05 * k; cam.updateProjectionMatrix();
        bloom.strength += 0.35 * k;
      }
      if (fx > 0) {
        U.uWarp.value = Math.max(U.uWarp.value, fx * WC * (0.3 + 0.5 * Math.min(1, low) + 0.4 * pb));
        U.uKaleido.value = Math.max(U.uKaleido.value, fx * KC * (bar % 2 === 0 ? 1 : 0.0));
        U.uSpeed.value = Math.max(U.uSpeed.value, fx * 0.5 * pd);
        U.uImpact.value = Math.max(U.uImpact.value, Math.min(0.45, fx * 0.45 * pb));
        if (fx >= 0.6 && s - ld < 2 / 24 && bar % 2 === 0 && low > 0.25) U.uImpact.value = 1;
        const p = PAL[((bar % 4) + 4) % 4], m = fx * 0.7;
        const c = U.uTint.value; c.set(c.x + (p[0] - c.x) * m, c.y + (p[1] - c.y) * m, c.z + (p[2] - c.z) * m);
        bloom.strength += fx * 0.45 * pb;
        if (cam) { const k = fx * pd; cam.fov *= 1 - 0.07 * k; cam.rotation.z += 0.04 * k * Math.sin(bar * 2.1); cam.updateProjectionMatrix(); }
      }
    },
  };
}
export { ease };
