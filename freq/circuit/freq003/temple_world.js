
// ================= THE TRACKER · 3: THE TEMPLE (stairs · hall · sanctum · exit) =================
const MODE = P.get('mode') || 'stairs';
const DAWN = MODE === 'exit';
const MAP = await (await fetch(P.get('env') || './env_stairs.json')).json();
const env = (t, k) => MAP[k][Math.min(MAP[k].length - 1, Math.max(0, Math.round(t * 24)))] || 0;
const noOutline = (m) => { m.userData.outlineParameters = { visible: false }; return m; };
const [gStairs, gWalk, gIdle, gInspect, gStand, gShadow, gGuard, gKneel] = await Promise.all(['stairs', 'walk', 'idle', 'kneel_inspect', 'kneel_stand', 'shadowbox', 'box_idle', 'kneel_down'].map(LD));
const T = new THREE.Scene();
const NOISE = `float h2(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); }
  float vn(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y); }
  float fbm(vec2 p){ float a=.5, s=0.; for(int i=0;i<5;i++){ s+=a*vn(p); p*=2.03; a*=.5; } return s; }`;
const SUN = new THREE.Vector3(0.1, DAWN ? 0.05 : 0.45, 1).normalize(); // behind the camera side: the stair face is lit
const skyMat = noOutline(new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false, uniforms: { uT: { value: 0 }, uDawn: { value: DAWN ? 1 : 0 } },
  vertexShader: `varying vec3 vD; void main(){ vD = normalize(position); gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
  fragmentShader: NOISE + `varying vec3 vD; uniform float uT, uDawn; void main(){ vec3 d = normalize(vD); float y = d.y; vec3 S = normalize(vec3(${SUN.x.toFixed(3)},${SUN.y.toFixed(3)},${SUN.z.toFixed(3)})); float sd = max(dot(d, S), 0.);
    vec3 c = mix(vec3(.1,.07,.14), vec3(.01,.012,.04), smoothstep(0., .6, y));
    vec2 sp = d.xz / max(y + .3, .05) * 70.; vec2 cell = floor(sp); vec2 fo = fract(sp) - .5 - (vec2(h2(cell), h2(cell + 7.)) - .5) * .6;
    c += vec3(.9,.9,1.) * step(.93, h2(cell)) * smoothstep(.13, 0., length(fo)) * smoothstep(.0, .25, y) * (1. - uDawn);
    vec3 dawn = mix(vec3(1.,.55,.28), vec3(.5,.42,.62), smoothstep(0., .2, y)); dawn = mix(dawn, vec3(.15,.2,.45), smoothstep(.2, .7, y));
    dawn += vec3(1.,.6,.3) * pow(sd, 8.) * .5 + vec3(1.,.85,.6) * pow(sd, 120.) * .8; dawn = mix(dawn, vec3(1.,.95,.85) * 1.2, smoothstep(.9993, .9996, sd));
    c = mix(c, dawn, uDawn); gl_FragColor = vec4(c, 1.); }` }));
T.add(new THREE.Mesh(new THREE.SphereGeometry(500, 48, 24), skyMat));
// carved stone: a canvas of blocks, cracks and glyph bands
const stoneTex = (() => { const c = document.createElement('canvas'); c.width = c.height = 512; const g = c.getContext('2d'); g.fillStyle = '#7a6a58'; g.fillRect(0, 0, 512, 512);
  for (let y = 0; y < 512; y += 64) for (let x = (y / 64) % 2 * 48; x < 512; x += 96) { g.strokeStyle = 'rgba(30,22,16,.6)'; g.lineWidth = 3; g.strokeRect(x, y, 96, 64); }
  for (let i = 0; i < 5000; i++) { const v = 70 + Math.random() * 70; g.fillStyle = `rgba(${v + 20},${v + 8},${v - 10},.25)`; g.fillRect(Math.random() * 512, Math.random() * 512, 1 + Math.random() * 3, 1 + Math.random() * 3); }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; return t; })();
const glyphTex = (() => { const c = document.createElement('canvas'); c.width = c.height = 512; const g = c.getContext('2d'); g.drawImage(stoneTex.image, 0, 0); g.strokeStyle = 'rgba(25,18,12,.85)'; g.lineWidth = 4;
  for (let i = 0; i < 70; i++) { const x = 20 + (i % 7) * 70, y = 20 + Math.floor(i / 7) * 50; g.beginPath(); const k = Math.floor(Math.random() * 4);
    if (k === 0) { g.arc(x + 18, y + 18, 14, 0, 7); g.moveTo(x + 18, y + 4); g.lineTo(x + 18, y + 32); } else if (k === 1) { g.moveTo(x, y + 30); g.lineTo(x + 18, y); g.lineTo(x + 36, y + 30); g.closePath(); g.moveTo(x + 22, y + 22); g.arc(x + 18, y + 22, 4, 0, 7); }
    else if (k === 2) { g.rect(x + 4, y + 4, 28, 26); g.moveTo(x + 30, y + 17); g.arc(x + 18, y + 17, 9, 0, 7); } else { g.moveTo(x, y); g.lineTo(x + 18, y + 16); g.lineTo(x + 36, y); g.moveTo(x + 18, y + 16); g.lineTo(x + 18, y + 32); } g.stroke(); }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; return t; })();
const stone = (rx, ry, col = 0xffffff) => { const t = stoneTex.clone(); t.needsUpdate = true; t.repeat.set(rx, ry); return toon(col, { map: t }); };
// ---------- exterior: the great stair cut into a cliff, braziers, the doorway at the top ----------
const SH = 0.22, SD = 0.24, NS = 76, STW = 5;  // step height/depth, count, width
const EXT = new THREE.Group(); T.add(EXT);
{ // each step laid as 3-5 hand-cut stones: varied widths, worn heights, tinted, with mossy joints and rubble
  const unit = new THREE.BoxGeometry(1, 1, 1); const MAXS = NS * 5; const steps = new THREE.InstancedMesh(unit, stone(0.25, 0.25), MAXS); const m4 = new THREE.Matrix4(), col = new THREE.Color(); let n = 0;
  const mossPts = [];
  for (let i = 0; i < NS; i++) { let x = -STW / 2; const k = 3 + Math.floor(rnd() * 3); const ws = Array.from({ length: k }, () => 0.6 + rnd()); const tw = ws.reduce((a, b) => a + b, 0);
    for (let j = 0; j < k; j++) { const w = (ws[j] / tw) * STW - 0.025; const wear = (rnd() - 0.5) * 0.035 - (Math.abs(x + w / 2) < 1.2 ? 0.02 : 0); // the centre is worn lower
      m4.compose(new THREE.Vector3(x + w / 2 + 0.0125, SH * (i + 0.5) + wear / 2, -SD * (i + 0.5) + (rnd() - 0.5) * 0.02), new THREE.Quaternion().setFromEuler(new THREE.Euler(0, (rnd() - 0.5) * 0.02, 0)), new THREE.Vector3(w, SH + wear, SD - 0.01));
      steps.setMatrixAt(n, m4); const v = 0.78 + rnd() * 0.3; col.setRGB(v * (1 + (rnd() - 0.5) * 0.08), v * 0.96, v * (0.9 + rnd() * 0.08)); steps.setColorAt(n, col); n++;
      if (rnd() < 0.5) mossPts.push([x + w, SH * (i + 1), -SD * i - 0.02]); x += w + 0.025; } }
  steps.count = n; steps.instanceColor.needsUpdate = true; EXT.add(steps);
  const tuft = new THREE.ConeGeometry(0.018, 0.055, 4); tuft.translate(0, 0.022, 0); const moss = new THREE.InstancedMesh(tuft, toon(0x34502a), mossPts.length * 3); let mn = 0;
  for (const [x, y, z] of mossPts) for (let r = 0; r < 3; r++) { m4.compose(new THREE.Vector3(x + (rnd() - 0.5) * 0.06, y, z - rnd() * 0.08), new THREE.Quaternion().setFromEuler(new THREE.Euler((rnd() - 0.5) * 0.8, rnd() * 6, (rnd() - 0.5) * 0.8)), new THREE.Vector3(1, 0.6 + rnd(), 1)); moss.setMatrixAt(mn++, m4); }
  EXT.add(moss);
  const rub = new THREE.InstancedMesh(new THREE.DodecahedronGeometry(1, 0), stone(0.3, 0.3), 160); for (let i = 0; i < 160; i++) { const st = Math.floor(rnd() * NS), sz = 0.04 + rnd() * 0.09; m4.compose(new THREE.Vector3((rnd() < 0.5 ? -1 : 1) * (STW / 2 - 0.15 - rnd() * 0.5), SH * (st + 1) + sz * 0.4, -SD * st - 0.05 - rnd() * 0.12), new THREE.Quaternion().setFromEuler(new THREE.Euler(rnd() * 3, rnd() * 3, 0)), new THREE.Vector3(sz, sz * 0.7, sz)); rub.setMatrixAt(i, m4); } EXT.add(rub);
  const fill = new THREE.Mesh(new THREE.BoxGeometry(STW, NS * SH, NS * SD), stone(2, 6, 0x6a5a4a)); fill.position.set(0, NS * SH / 2 - SH, -NS * SD / 2 - 0.12); fill.scale.y = 0.98; /* solid fill removed: it buried the stair */
  for (const s of [-1, 1]) { const rail = new THREE.Mesh(new THREE.BoxGeometry(0.7, NS * SH + 1.2, NS * SD + 1), stone(1, 8, 0x5a4a3c)); rail.position.set(s * (STW / 2 + 0.35), (NS * SH) / 2 - 0.3, -NS * SD / 2); rail.rotation.x = Math.atan2(NS * SH, NS * SD) * 0; EXT.add(rail); }
  const cliff = new THREE.Mesh(new THREE.BoxGeometry(160, 60, 80), stone(8, 4, 0x5a4636)); cliff.position.set(0, NS * SH - 30, -NS * SD - 40); EXT.add(cliff);
  const top = new THREE.Mesh(new THREE.BoxGeometry(24, 1, 14), stone(6, 3)); top.position.set(0, NS * SH - 0.5, -NS * SD - 7); EXT.add(top);
  for (const s of [-1, 1]) { const p = new THREE.Mesh(new THREE.BoxGeometry(1.6, 12, 1.6), toon(0xffffff, { map: glyphTex })); p.position.set(s * 3.2, NS * SH + 6, -NS * SD - 3); EXT.add(p); }
  const lintel = new THREE.Mesh(new THREE.BoxGeometry(8.4, 1.6, 1.8), stone(3, 1)); lintel.position.set(0, NS * SH + 12.6, -NS * SD - 3); EXT.add(lintel);
  const doorGlow = new THREE.Mesh(new THREE.PlaneGeometry(4.8, 11.2), noOutline(new THREE.MeshBasicMaterial({ color: new THREE.Color(1, 0.62, 0.28).multiplyScalar(DAWN ? 0.9 : 1.6) }))); doorGlow.position.set(0, NS * SH + 5.6, -NS * SD - 3.6); EXT.add(doorGlow);
  // desert floor far below the cliff stair
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(800, 800), toon(0x7a5a44)); floor.rotation.x = -Math.PI / 2; floor.position.y = -0.01; EXT.add(floor);
  for (let i = 0; i < 20; i++) { const a = (rnd() - 0.5) * 3, r = 150 + rnd() * 200; const h = 20 + rnd() * 40, w = 12 + rnd() * 30; const b = new THREE.Mesh(new THREE.CylinderGeometry(w * 0.8, w, h, 7), stone(3, 2, 0x6a4a36)); b.position.set(Math.sin(a) * r, h / 2 - 5, Math.cos(a) * r); EXT.add(b); }
}
// braziers up both sides of the stair, live fire
const soft = (() => { const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d'); const gr = g.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.35, 'rgba(255,255,255,.35)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c); })();
const fires = []; const FPN = 40;
function brazier(parent, x, y, z, light) { const bowl = new THREE.Mesh(new THREE.CylinderGeometry(0.45, 0.2, 0.45, 10), toon(0x2a2018)); bowl.position.set(x, y + 0.9, z); parent.add(bowl);
  const post = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.14, 0.9, 6), toon(0x2a2018)); post.position.set(x, y + 0.45, z); parent.add(post);
  const g = new THREE.BufferGeometry(), pos = new Float32Array(FPN * 3); g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const p = new THREE.Points(g, new THREE.PointsMaterial({ map: soft, size: 0.5, color: 0xff9a40, transparent: true, opacity: 0.9, depthWrite: false, blending: THREE.AdditiveBlending })); p.frustumCulled = false; parent.add(p);
  const seeds = []; for (let i = 0; i < FPN; i++) seeds.push([rnd() - 0.5, rnd(), rnd() - 0.5]);
  let L = null; if (light) { L = new THREE.PointLight(0xff8a3a, 14, 14, 1.4); L.position.set(x, y + 1.6, z); parent.add(L); }
  fires.push({ g, pos, seeds, x, y: y + 1.1, z, L }); }
for (let i = 6; i < NS; i += 14) for (const s of [-1, 1]) brazier(EXT, s * (STW / 2 + 0.35), SH * (i + 2.7), -SD * i, s < 0);
// ---------- interior: the hall of pillars and the sanctum (far from the exterior) ----------
const IX = 600, INT = new THREE.Group(); INT.position.x = IX; T.add(INT);
{ const floor = new THREE.Mesh(new THREE.PlaneGeometry(10, 70), stone(4, 24, 0x8a7a68)); floor.rotation.x = -Math.PI / 2; floor.position.z = -30; INT.add(floor);
  const ceil = new THREE.Mesh(new THREE.PlaneGeometry(10, 70), stone(4, 24, 0x3a3028)); ceil.rotation.x = Math.PI / 2; ceil.position.set(0, 7, -30); INT.add(ceil);
  for (const s of [-1, 1]) { const wall = new THREE.Mesh(new THREE.PlaneGeometry(70, 7), toon(0xffffff, { map: (() => { const t = glyphTex.clone(); t.needsUpdate = true; t.repeat.set(10, 1); return t; })() })); wall.rotation.y = -s * Math.PI / 2; wall.position.set(s * 4.6, 3.5, -30); INT.add(wall); }
  for (let z = 2; z > -56; z -= 3.2) for (const s of [-1, 1]) { const p = new THREE.Mesh(new THREE.BoxGeometry(0.9, 7, 0.9), toon(0xffffff, { map: glyphTex })); p.position.set(s * 3.2, 3.5, z); INT.add(p);
    if (Math.round(z * 10) % 64 === 20) brazier(INT, s * 2.6, 0, z, true); }
  for (let z = 2; z > -56; z -= 3.2) { const beam = new THREE.Mesh(new THREE.BoxGeometry(9, 0.5, 0.6), stone(3, 1, 0x4a3c30)); beam.position.set(0, 6.7, z); INT.add(beam); }
  const endW = new THREE.Mesh(new THREE.PlaneGeometry(10, 7), toon(0xffffff, { map: glyphTex })); endW.position.set(0, 3.5, 4.2); endW.rotation.y = Math.PI; INT.add(endW);
  const entry = new THREE.Mesh(new THREE.PlaneGeometry(2.6, 5), noOutline(new THREE.MeshBasicMaterial({ color: new THREE.Color(0.35, 0.4, 0.7) }))); entry.position.set(0, 2.5, 4.15); entry.rotation.y = Math.PI; INT.add(entry);
  const glyph = new THREE.Mesh(new THREE.CircleGeometry(0.7, 24), noOutline(new THREE.MeshBasicMaterial({ color: new THREE.Color(1, 0.7, 0.3).multiplyScalar(0.9), transparent: true, opacity: 0.85 }))); glyph.rotation.x = -Math.PI / 2; glyph.position.set(0, 0.02, -24); INT.add(glyph); window.__glyph = glyph;
  const sdoor = new THREE.Mesh(new THREE.PlaneGeometry(3, 6), noOutline(new THREE.MeshBasicMaterial({ color: new THREE.Color(1, 0.78, 0.4).multiplyScalar(2) }))); sdoor.position.set(0, 3, -56); INT.add(sdoor); }
// the sanctum: a round chamber, an oculus of light, stone rings that turn around him
const SZ = -75, SAN = new THREE.Group(); SAN.position.set(IX, 0, SZ); T.add(SAN);
const wallS = new THREE.Mesh(new THREE.CylinderGeometry(14, 14, 18, 48, 1, true), toon(0xffffff, { map: (() => { const t = glyphTex.clone(); t.needsUpdate = true; t.repeat.set(12, 2); return t; })(), side: THREE.BackSide })); wallS.position.y = 9; SAN.add(wallS);
const floorS = new THREE.Mesh(new THREE.CircleGeometry(14, 48), stone(6, 6, 0x6a5a48)); floorS.rotation.x = -Math.PI / 2; SAN.add(floorS);
const dais = new THREE.Mesh(new THREE.CylinderGeometry(2.2, 2.5, 0.4, 32), stone(2, 1)); dais.position.y = 0.2; SAN.add(dais);
const beamMat = noOutline(new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, uniforms: { uT: { value: 0 }, uGain: { value: 1 } },
  vertexShader: `varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
  fragmentShader: `varying vec2 vUv; uniform float uT, uGain; void main(){ float e = pow(sin(3.14159 * fract(vUv.x * 2.)), 2.); float f = smoothstep(0., .4, vUv.y) * (.8 + .2 * sin(uT * 2. + vUv.y * 10.));
    gl_FragColor = vec4(vec3(1., .82, .5) * clamp(e * f * .09 * uGain, 0., 3.), 1.); }` }));
const oculus = new THREE.Mesh(new THREE.CylinderGeometry(1.6, 2.4, 22, 32, 1, true), beamMat); oculus.position.y = 11; SAN.add(oculus);
const ringMatS = toon(0xffffff, { map: glyphTex, emissive: 0x2a1a08 });
const SR = [3.4, 5.0, 6.8, 8.8].map((r, i) => { const m = new THREE.Mesh(new THREE.TorusGeometry(r, 0.18 + i * 0.05, 8, 96), ringMatS); m.position.y = 1.6 + i * 0.3; SAN.add(m); return m; });
const glowRingMat = noOutline(new THREE.MeshBasicMaterial({ color: new THREE.Color(1, 0.75, 0.35).multiplyScalar(1.5), transparent: true, opacity: 0.9, blending: THREE.AdditiveBlending, depthWrite: false }));
const GR = [3.4, 5.0, 6.8, 8.8].map((r) => { const m = new THREE.Mesh(new THREE.TorusGeometry(r, 0.025, 6, 160), glowRingMat); m.position.y = 1.6; SAN.add(m); return m; });
const geoMat = noOutline(new THREE.MeshBasicMaterial({ color: 0xffc860, wireframe: true, transparent: true, opacity: 0.0, blending: THREE.AdditiveBlending, depthWrite: false }));
const shells = [2.2, 3.6].map((r, i) => { const m = new THREE.Mesh(new THREE.IcosahedronGeometry(r, i), geoMat); m.position.y = 1.2; SAN.add(m); return m; });
const sanL = new THREE.PointLight(0xffb060, 30, 30, 1.2); sanL.position.set(0, 9, 0); SAN.add(sanL);
// dust in the light
const DN = 800, dGeo = new THREE.BufferGeometry(), dPos = new Float32Array(DN * 3), dSeed = []; for (let i = 0; i < DN; i++) dSeed.push([(rnd() - 0.5) * 12, rnd() * 7, (rnd() - 0.5) * 12, rnd()]);
dGeo.setAttribute('position', new THREE.BufferAttribute(dPos, 3));
const dust = new THREE.Points(dGeo, new THREE.PointsMaterial({ map: soft, size: 0.05, color: 0xffd8a0, transparent: true, opacity: 0.55, depthWrite: false, blending: THREE.AdditiveBlending })); dust.frustumCulled = false; T.add(dust);
// light
const keyL = new THREE.DirectionalLight(DAWN ? 0xffb070 : 0x8890c8, DAWN ? 2.4 : 2.8); keyL.position.copy(SUN).multiplyScalar(100); T.add(keyL);
T.add(new THREE.HemisphereLight(DAWN ? 0x8a90c0 : 0x3a3a68, 0x3a2414, 1.6));
for (let z = 0; z > -56; z -= 6.4) { const L = new THREE.PointLight(0xff9a48, 16, 11, 1.3); L.position.set(IX + (Math.round(z / 6.4) % 2 ? 2.4 : -2.4), 4.2, z); T.add(L); }
T.fog = new THREE.Fog(DAWN ? 0xc08a78 : 0x140f1a, 30, 400);
// him
const hero = makeHero(gWalk); T.add(hero.root);
const strip = (c) => { c.tracks = c.tracks.filter((tr) => !/Hips\.position$/.test(tr.name)); return c; };
const CL = { stairs: strip(gStairs.animations[0]), walk: strip(gWalk.animations[0]), idle: gIdle.animations[0], inspect: gInspect.animations[0], stand: gStand.animations[0], shadow: strip(gShadow.animations[0]), guard: strip(gGuard.animations[0]), kneel: gKneel.animations[0] };
const ACT = Object.fromEntries(Object.entries(CL).map(([k, c]) => { const a = hero.mixer.clipAction(c); a.play(); a.setEffectiveWeight(0); return [k, a]; }));
function pose(ws) { for (const [k, a] of Object.entries(ACT)) { const v = ws[k]; a.setEffectiveWeight(v ? v[0] : 0); if (v) { const d = a.getClip().duration; a.time = v[2] ? Math.min(d - 1e-3, Math.max(0, v[1])) : ((v[1] % d) + d) % d; } } hero.mixer.update(0); }
const camT = new THREE.PerspectiveCamera(38, W / H, 0.05, 1200);
const A = T, camA = camT, B = null;
window.SC = { cam: camT, hero };
