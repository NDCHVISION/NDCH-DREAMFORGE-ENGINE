
// ================= THE TRACKER · 1: NIGHT FOREST (intro 0-17.43 · move 17.43-32.09 · sprint 32.09-44.92 · tail 195.67-201.2) =================
const MODE = P.get('mode') || 'intro';
const MAP = await (await fetch(P.get('env') || './env_fintro.json')).json();
const env = (t, k) => MAP[k][Math.min(MAP[k].length - 1, Math.max(0, Math.round(t * 24)))] || 0;
const noOutline = (m) => { m.userData.outlineParameters = { visible: false }; return m; };
const [gWalk, gInspect, gStand, gRun, gSprint, gIdle] = await Promise.all(['walk', 'kneel_inspect', 'kneel_stand', 'run', 'sprint', 'idle'].map(LD));
const F = new THREE.Scene();
const NOISE = `float h2(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); }
  float vn(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y); }
  float fbm(vec2 p){ float a=.5, s=0.; for(int i=0;i<5;i++){ s+=a*vn(p); p*=2.03; a*=.5; } return s; }`;
// sky through the canopy: deep teal-black, a cold moon high behind the trees, thin cloud
const MOON = new THREE.Vector3(-0.35, 0.55, -1).normalize();
const skyMat = noOutline(new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false, uniforms: { uT: { value: 0 } },
  vertexShader: `varying vec3 vD; void main(){ vD = normalize(position); gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
  fragmentShader: NOISE + `varying vec3 vD; uniform float uT; void main(){ vec3 d = normalize(vD); float y = d.y; float sd = max(dot(d, normalize(vec3(${MOON.x.toFixed(3)},${MOON.y.toFixed(3)},${MOON.z.toFixed(3)}))), 0.);
    vec3 c = mix(vec3(.20,.34,.38), vec3(.035,.07,.12), smoothstep(-.05, .75, y));
    c += vec3(.45,.62,.72) * pow(sd, 6.) * .35 + vec3(.6,.75,.85) * pow(sd, 40.) * .6 + vec3(.9,.95,1.) * smoothstep(.9993, .9996, sd);
    vec2 sp = d.xz / max(y + .3, .05) * 60.; vec2 cell = floor(sp); vec2 fo = fract(sp) - .5 - (vec2(h2(cell), h2(cell + 7.)) - .5) * .6;
    c += vec3(.8,.9,1.) * step(.95, h2(cell)) * smoothstep(.12, 0., length(fo)) * smoothstep(.2, .6, y) * .7;
    float cl = smoothstep(.55, .8, fbm(d.xz / max(y + .1, .05) * .8 + vec2(uT * .01, 0.))) * smoothstep(.1, .4, y); c = mix(c, vec3(.12,.2,.24) + vec3(.6,.72,.8) * pow(sd, 5.) * .7, cl * .55);
    gl_FragColor = vec4(c, 1.); }` }));
F.add(new THREE.Mesh(new THREE.SphereGeometry(300, 32, 16), skyMat));
// forest floor: mossy earth with leaf litter, a worn trail along z
const floorTex = (() => { const c = document.createElement('canvas'); c.width = c.height = 512; const g = c.getContext('2d'); g.fillStyle = '#4a5844'; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 7000; i++) { const r = Math.random(); g.fillStyle = r < 0.5 ? `rgba(${50 + Math.random() * 40},${40 + Math.random() * 30},${25 + Math.random() * 20},.6)` : `rgba(${30 + Math.random() * 30},${60 + Math.random() * 40},${30 + Math.random() * 20},.5)`;
    g.beginPath(); g.ellipse(Math.random() * 512, Math.random() * 512, 1 + Math.random() * 5, 1 + Math.random() * 2.5, Math.random() * 3, 0, 7); g.fill(); }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(30, 60); t.colorSpace = THREE.SRGBColorSpace; return t; })();
const gy = (x, z) => 0.25 * Math.sin(x * 0.21 + z * 0.13) + 0.15 * Math.sin(z * 0.31) + 0.04 * Math.abs(x) * Math.min(1, Math.abs(x) * 0.15);
const FG = new THREE.PlaneGeometry(80, 300, 160, 600); FG.rotateX(-Math.PI / 2); { const p = FG.attributes.position; for (let i = 0; i < p.count; i++) p.setY(i, gy(p.getX(i), p.getZ(i))); FG.computeVertexNormals(); }
F.add(new THREE.Mesh(FG, toon(0x8a9a80, { map: floorTex })));
// trees: tall dark trunks with root flare, canopy masses high up; a clear trail corridor |x|<2.2
const trunkMat = toon(0x4a4038), canopyMat = toon(0x13241a);
const TN = 900; const trunkGeo = new THREE.CylinderGeometry(0.22, 0.42, 1, 7); trunkGeo.translate(0, 0.5, 0);
const trunks = new THREE.InstancedMesh(trunkGeo, trunkMat, TN), crowns = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1, 0), canopyMat, TN * 2);
{ const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(); let n = 0, k = 0;
  while (n < TN) { const x = (rnd() - 0.5) * 70, z = -140 + rnd() * 280; if (Math.abs(x) < 2.2 + 0.6 * Math.sin(z * 0.1)) continue; const h = 14 + rnd() * 14, w = 0.7 + rnd() * 0.9;
    e.set((rnd() - 0.5) * 0.06, rnd() * 6, (rnd() - 0.5) * 0.06); q.setFromEuler(e); m4.compose(new THREE.Vector3(x, gy(x, z) - 0.2, z), q, new THREE.Vector3(w, h, w)); trunks.setMatrixAt(n++, m4);
    for (let j = 0; j < 2; j++) { const s = 2.5 + rnd() * 3.5; m4.compose(new THREE.Vector3(x + (rnd() - 0.5) * 3, h - 1 + rnd() * 4, z + (rnd() - 0.5) * 3), q, new THREE.Vector3(s, s * 0.7, s)); crowns.setMatrixAt(k++, m4); } }
  F.add(trunks); F.add(crowns); }
// ferns and undergrowth
{ const fern = new THREE.ConeGeometry(0.05, 0.7, 3); fern.translate(0, 0.33, 0); const N = 14000; const ferns = new THREE.InstancedMesh(fern, toon(0x22382a), N); const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler();
  for (let i = 0; i < N; i++) { const x = (rnd() - 0.5) * 50, z = -140 + rnd() * 280; if (Math.abs(x) < 1.4) { i--; continue; } e.set((rnd() - 0.5) * 0.7, rnd() * 6, (rnd() - 0.5) * 0.7); q.setFromEuler(e); const s = 0.6 + rnd() * 1.2; m4.compose(new THREE.Vector3(x, gy(x, z), z), q, new THREE.Vector3(s, s * (0.5 + rnd()), s)); ferns.setMatrixAt(i, m4); }
  F.add(ferns); }
// fallen log and boulders near the trail for foreground depth
for (let i = 0; i < 40; i++) { const x = (rnd() < 0.5 ? -1 : 1) * (2.4 + rnd() * 6), z = -120 + rnd() * 240; const s = 0.3 + rnd() * 0.9; const b = new THREE.Mesh(new THREE.DodecahedronGeometry(s, 1), toon(0x3a3e36)); b.position.set(x, gy(x, z) + s * 0.3, z); b.scale.y = 0.6; F.add(b); }
// the tracks he reads: hoof/paw prints in the mud ahead of the kneel spot
const KZ = -6; const prints = new THREE.Group(); for (let i = 0; i < 14; i++) { const p = new THREE.Mesh(new THREE.CircleGeometry(0.07, 10), noOutline(new THREE.MeshBasicMaterial({ color: 0x0c0d0a }))); p.rotation.x = -Math.PI / 2; p.position.set(0.18 * (i % 2 ? 1 : -1) + Math.sin(i * 0.7) * 0.15, gy(0, KZ - i * 0.45) + 0.02, KZ - 0.4 - i * 0.45); p.scale.set(1, 1.4, 1); prints.add(p); } F.add(prints);
// moonlight shafts through the canopy (additive), fog volume, fireflies
const shaftMat = noOutline(new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, uniforms: { uT: { value: 0 }, uGain: { value: 1 } },
  vertexShader: `varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
  fragmentShader: `varying vec2 vUv; uniform float uT, uGain; void main(){ float e = pow(sin(3.14159 * fract(vUv.x * 2.)), 3.); float f = smoothstep(0., .5, vUv.y) * smoothstep(1., .85, vUv.y) * (.75 + .25 * sin(uT * .9 + vUv.x * 7.));
    vec3 c = vec3(.55,.72,.85) * clamp(e * f * .06 * uGain, 0., 2.); gl_FragColor = vec4(c, 1.); }` }));
const shafts = []; for (let i = 0; i < 26; i++) { const m = new THREE.Mesh(new THREE.CylinderGeometry(0.4 + rnd() * 0.6, 1.6 + rnd() * 1.4, 30, 16, 1, true), shaftMat); const z = -130 + rnd() * 260;
  m.position.set((rnd() - 0.5) * 16, 13, z); m.rotation.set(0.32, 0, -0.18 + (rnd() - 0.5) * 0.1); F.add(m); shafts.push(m); }
F.fog = new THREE.FogExp2(0x3b6870, 0.05);
// a pool of moonlight on the trail where the tracks are
const pool = new THREE.SpotLight(0xb8d4ff, 130, 40, 0.3, 0.9, 1.2); pool.position.set(1.5, 16, KZ - 3); pool.target.position.set(0, 0, KZ - 1); F.add(pool); F.add(pool.target);
const soft = (() => { const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d'); const gr = g.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.35, 'rgba(255,255,255,.35)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c); })();
const FN = 600, ffGeo = new THREE.BufferGeometry(), ffPos = new Float32Array(FN * 3), ffSeed = []; for (let i = 0; i < FN; i++) ffSeed.push([(rnd() - 0.5) * 24, 0.3 + rnd() * 3.5, (rnd() - 0.5) * 60, rnd()]);
ffGeo.setAttribute('position', new THREE.BufferAttribute(ffPos, 3));
const flies = new THREE.Points(ffGeo, new THREE.PointsMaterial({ map: soft, size: 0.09, color: 0xd4ff8a, transparent: true, opacity: 0.9, depthWrite: false, blending: THREE.AdditiveBlending })); flies.frustumCulled = false; F.add(flies);
// light: cold moon key from above-behind, faint green bounce
const moonL = new THREE.DirectionalLight(0xb0cce0, 3.2); moonL.position.copy(MOON).multiplyScalar(60); F.add(moonL);
F.add(new THREE.HemisphereLight(0x6a98a8, 0x1c2a1c, 1.6));
// ground mist: drifting noise sheets that catch the moon (additive)
const mistMat = noOutline(new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false, uniforms: { uT: { value: 0 } },
  vertexShader: `varying vec2 vUv; varying vec3 vW; void main(){ vUv=uv; vW=(modelMatrix*vec4(position,1.)).xyz; gl_Position=projectionMatrix*viewMatrix*vec4(vW,1.); }`,
  fragmentShader: NOISE + `varying vec2 vUv; varying vec3 vW; uniform float uT; void main(){ float n = fbm(vW.xz * .18 + vec2(uT * .05, uT * .02)); float m = smoothstep(.45, .85, n) * smoothstep(0., .25, vUv.x) * smoothstep(1., .75, vUv.x) * smoothstep(0., .1, vUv.y) * smoothstep(1., .9, vUv.y) * smoothstep(5., 12., length(vW - cameraPosition));
    gl_FragColor = vec4(vec3(.42,.6,.66) * m * .13, 1.); }` }));
for (let i = 0; i < 3; i++) { const m = new THREE.Mesh(new THREE.PlaneGeometry(60, 280), mistMat); m.rotation.x = -Math.PI / 2; m.position.set(0, 0.04 + i * 0.12, 0); F.add(m); }
// far glow down the trail: the clearing he is heading for (fog catches it, backlights him)
const glow = new THREE.Sprite(new THREE.SpriteMaterial({ map: soft, color: 0x5f8a8e, transparent: true, opacity: 0.35, depthWrite: false, blending: THREE.AdditiveBlending, fog: false }));
glow.scale.set(110, 60, 1); glow.position.set(0, 4, -170); F.add(glow);
// hanging moss strands from the crowns
{ const g = new THREE.CylinderGeometry(0.015, 0.004, 1, 3); g.translate(0, -0.5, 0); const N = 2600; const ms = new THREE.InstancedMesh(g, toon(0x3a5a40), N); const m4 = new THREE.Matrix4(), q = new THREE.Quaternion();
  for (let i = 0; i < N; i++) { const x = (rnd() - 0.5) * 40, z = -140 + rnd() * 280; if (Math.abs(x) < 1.6) { i--; continue; } const L = 1.5 + rnd() * 5; m4.compose(new THREE.Vector3(x, 9 + rnd() * 9, z), q, new THREE.Vector3(1, L, 1)); ms.setMatrixAt(i, m4); } F.add(ms); }
// him
const hero = makeHero(gWalk); F.add(hero.root);
const strip = (c) => { c.tracks = c.tracks.filter((tr) => !/Hips\.position$/.test(tr.name)); return c; };
const CL = { walk: strip(gWalk.animations[0]), inspect: gInspect.animations[0], stand: gStand.animations[0], run: strip(gRun.animations[0]), sprint: strip(gSprint.animations[0]), idle: gIdle.animations[0] };
const ACT = Object.fromEntries(Object.entries(CL).map(([k, c]) => { const a = hero.mixer.clipAction(c); a.play(); a.setEffectiveWeight(0); return [k, a]; }));
function pose(ws) { // ws: {name: [weight, time]}
  for (const [k, a] of Object.entries(ACT)) { const v = ws[k]; a.setEffectiveWeight(v ? v[0] : 0); if (v) { const d = a.getClip().duration; a.time = Math.min(d - 1e-3, Math.max(0, v[1] % (v[2] ? 1e9 : d))); } } hero.mixer.update(0); }
const camF = new THREE.PerspectiveCamera(38, W / H, 0.05, 400);
const A = F, camA = camF, B = null;
window.SC = { cam: camF, hero };
