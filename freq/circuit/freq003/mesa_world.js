
// ================= THE TRACKER · 2: CANYON, MESA AND DUNES (climb · desert · storm · dunewalk · dunerun) =================
const MODE = P.get('mode') || 'climb';
const DAWN = MODE === 'dunewalk' || MODE === 'dunerun', DUNES = DAWN, STORM = MODE === 'storm';
const MAP = await (await fetch(P.get('env') || './env_climb.json')).json();
const env = (t, k) => MAP[k][Math.min(MAP[k].length - 1, Math.max(0, Math.round(t * 24)))] || 0;
const noOutline = (m) => { m.userData.outlineParameters = { visible: false }; return m; };
const [gRun, gLedge, gIdle, gKneel, gInspect, gShadow, gWalk, gSprint] = await Promise.all(['run', 'ledge', 'idle', 'kneel_down', 'kneel_inspect', 'shadowbox', 'walk', 'sprint'].map(LD));
const M = new THREE.Scene();
const NOISE = `float h2(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); }
  float vn(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y); }
  float fbm(vec2 p){ float a=.5, s=0.; for(int i=0;i<5;i++){ s+=a*vn(p); p*=2.03; a*=.5; } return s; }`;
const SUN = DAWN ? new THREE.Vector3(0.6, 0.06, -1).normalize() : new THREE.Vector3(0.5, 0.6, 1).normalize();
// sky: desert night with the milky way and meteors, a storm ceiling, or a burning sunrise over the dunes
const skyMat = noOutline(new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false, uniforms: { uT: { value: 0 }, uMode: { value: DAWN ? 2 : STORM ? 1 : 0 }, uFlash: { value: 0 }, uMet: { value: 0 } },
  vertexShader: `varying vec3 vD; void main(){ vD = normalize(position); gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
  fragmentShader: NOISE + `varying vec3 vD; uniform float uT, uMode, uFlash, uMet;
    void main(){ vec3 d = normalize(vD); float y = d.y; vec3 S = normalize(vec3(${SUN.x.toFixed(3)},${SUN.y.toFixed(3)},${SUN.z.toFixed(3)})); float sd = max(dot(d, S), 0.);
      vec3 c;
      if (uMode > 1.5) { // sunrise: indigo high, rose and gold at the horizon, a white-gold sun
        c = mix(vec3(1.,.55,.28), vec3(.55,.42,.6), smoothstep(0., .18, y)); c = mix(c, vec3(.14,.18,.4), smoothstep(.18, .7, y));
        c += vec3(1.,.6,.3) * pow(sd, 8.) * .5 + vec3(1.,.85,.6) * pow(sd, 120.) * .8; c = mix(c, vec3(1.,.95,.85) * 1.2, smoothstep(.9993, .9996, sd));
        float cl = smoothstep(.5, .8, fbm(d.xz / max(y + .06, .03) * .4 + vec2(uT * .01, 0.))) * smoothstep(.02, .1, y) * smoothstep(.5, .15, y);
        c = mix(c, mix(vec3(.45,.3,.45), vec3(1.,.6,.4), pow(sd, 2.) + .2), cl * .8);
      } else {
        c = mix(vec3(.30,.24,.44), vec3(.035,.045,.13), smoothstep(-.02, .55, y)); vec3 MV = normalize(vec3(-.3,.32,-1.)); float md = max(dot(d, MV), 0.); c += vec3(.5,.55,.8) * pow(md, 8.) * .45 * (1. - uMode * .7) + vec3(.95,.95,1.) * smoothstep(.9994, .9997, md) * (1. - uMode);
        vec2 sp = d.xz / max(y + .3, .05) * 70.; vec2 cell = floor(sp); vec2 fo = fract(sp) - .5 - (vec2(h2(cell), h2(cell + 7.)) - .5) * .6;
        float st = step(.93, h2(cell)) * smoothstep(.13, 0., length(fo)) * smoothstep(.0, .25, y) * (.6 + .4 * sin(uT * 2. + h2(cell) * 30.));
        float band = exp(-pow(dot(d, normalize(vec3(.4, .7, .6))) * 3.2, 2.)); // the milky way
        c += vec3(.45,.4,.65) * band * fbm(d.xz * 6. + 2.) * .8 * (1. - uMode) + vec3(.9,.9,1.) * st * (1. - uMode * .9);
        // meteors: thin streaks crossing on a slow cadence
        for (int i = 0; i < 3; i++) { float fi = float(i); float ph = fract(uT * .18 + fi * .37); vec2 o = vec2(-.6 + fi * .5 + ph * .9, .55 - ph * .35);
          vec2 q = d.xz / max(y, .05) * .5 - o; float along = dot(q, normalize(vec2(1., -.6))); float across = abs(dot(q, normalize(vec2(.6, 1.))));
          c += vec3(.8,.9,1.) * smoothstep(.004, 0., across) * smoothstep(0., .08, along) * smoothstep(.25, .0, along) * smoothstep(.15, .4, y) * uMet; }
        if (uMode > .5) { c *= .3; float cl = fbm(d.xz / max(y + .15, .05) * .5 + vec2(uT * .05, uT * .02)); float cl2 = fbm(d.xz / max(y + .2, .05) * 1.4 - vec2(uT * .08, 0.)); vec3 cc = mix(vec3(.06,.07,.12), vec3(.17,.18,.28), smoothstep(.3, .8, cl2)) + vec3(.6,.7,1.) * uFlash * (cl + cl2 * .5); c = mix(c, cc, smoothstep(.25, .55, cl) * smoothstep(-.02, .1, y)); c += vec3(.4,.5,.8) * uFlash * .3; }
      }
      gl_FragColor = vec4(c, 1.); }` }));
M.add(new THREE.Mesh(new THREE.SphereGeometry(400, 48, 24), skyMat));
// terrain: a canyon floor, the stepped cliff he climbs, the mesa top (night modes) — or rolling dunes (dawn modes)
const STEP_H = 1.68, STEP_D = 0.9, WALL_Z = -2, NSTEP = 3, TOP = STEP_H * NSTEP;
const rockTex = (() => { const c = document.createElement('canvas'); c.width = c.height = 512; const g = c.getContext('2d'); g.fillStyle = DAWN ? '#c88a5a' : '#b88466'; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 120; i++) { g.fillStyle = `rgba(${90 + Math.random() * 80},${50 + Math.random() * 40},${30 + Math.random() * 30},.35)`; g.fillRect(0, Math.random() * 512, 512, 2 + Math.random() * 10); } // strata
  for (let i = 0; i < 6000; i++) { const v = 60 + Math.random() * 90; g.fillStyle = `rgba(${v + 30},${v},${v - 20},.25)`; g.fillRect(Math.random() * 512, Math.random() * 512, 1 + Math.random() * 3, 1 + Math.random() * 3); }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(2, 2); t.colorSpace = THREE.SRGBColorSpace; return t; })();
const rock = toon(0xffffff, { map: rockTex });
let groundY;
if (!DUNES) {
  groundY = (x, z) => (z > WALL_Z ? 0 : TOP) + 0.06 * Math.sin(x * 1.3 + z * 0.7);
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(400, 400, 1, 1), toon(0xe8d0c0, { map: rockTex })); floor.rotation.x = -Math.PI / 2; floor.position.set(0, 0, 150); M.add(floor);
  for (let i = 0; i < NSTEP; i++) { const b = new THREE.Mesh(new THREE.BoxGeometry(60, STEP_H, 200), rock); b.position.set(0, STEP_H * (i + 0.5), WALL_Z - i * STEP_D - 100); M.add(b); }
  // jagged boulders along the wall foot and broken rock flakes on the face
  for (let i = 0; i < 60; i++) { const x = (rnd() - 0.5) * 50; if (Math.abs(x) < 1.5) continue; const s = 0.3 + rnd() * 1.2; const b = new THREE.Mesh(new THREE.DodecahedronGeometry(s, 0), rock); b.position.set(x, s * 0.4, WALL_Z + 0.4 + rnd() * 3); b.rotation.set(rnd(), rnd(), rnd()); M.add(b); }
  // the mesa top: sand-dusted rock with scattered stones toward the far edge
  const sand = new THREE.Mesh(new THREE.PlaneGeometry(60, 60, 60, 60), toon(0xf0d8c0, { map: rockTex })); sand.rotation.x = -Math.PI / 2; sand.position.set(0, TOP + 0.01, WALL_Z - NSTEP * STEP_D - 30); M.add(sand);
  // the far side of the canyon: layered mesas and buttes in silhouette
  for (let i = 0; i < 26; i++) { const a = (rnd() - 0.5) * 2.4, r = 120 + rnd() * 160; const h = 20 + rnd() * 50, w = 10 + rnd() * 40;
    const b = new THREE.Mesh(new THREE.CylinderGeometry(w * 0.8, w, h, 7), rock); b.position.set(Math.sin(a) * r, h / 2 - 5, 30 + Math.cos(a) * r); M.add(b); }
} else {
  groundY = (x, z) => 2.2 * Math.sin(x * 0.06 + 0.4 * Math.sin(z * 0.03)) * Math.sin(z * 0.04) + 1.2 * Math.sin(x * 0.13 - z * 0.05) + 0.4 * Math.sin(x * 0.4 + z * 0.3);
  const DG = new THREE.PlaneGeometry(600, 600, 300, 300); DG.rotateX(-Math.PI / 2); { const p = DG.attributes.position; for (let i = 0; i < p.count; i++) p.setY(i, groundY(p.getX(i), p.getZ(i))); DG.computeVertexNormals(); }
  const sandTex = (() => { const c = document.createElement('canvas'); c.width = c.height = 512; const g = c.getContext('2d'); g.fillStyle = '#e0a878'; g.fillRect(0, 0, 512, 512);
    for (let i = 0; i < 300; i++) { g.strokeStyle = `rgba(${150 + Math.random() * 60},${90 + Math.random() * 40},${60},.25)`; g.lineWidth = 1 + Math.random() * 2; g.beginPath(); const y = Math.random() * 512; g.moveTo(0, y); for (let x = 0; x <= 512; x += 32) g.lineTo(x, y + Math.sin(x * 0.05 + i) * 6); g.stroke(); } // wind ripples
    const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(60, 60); t.colorSpace = THREE.SRGBColorSpace; return t; })();
  M.add(new THREE.Mesh(DG, toon(0xffffff, { map: sandTex })));
  for (let i = 0; i < 14; i++) { const a = -1 + rnd() * 2, r = 220 + rnd() * 120; const h = 25 + rnd() * 45, w = 15 + rnd() * 35; const b = new THREE.Mesh(new THREE.CylinderGeometry(w * 0.75, w, h, 7), rock); b.position.set(Math.sin(a) * r, h / 2 - 8, -Math.cos(a) * r); M.add(b); }
}
// rain and lightning for the storm
const RN = STORM ? 2600 : 0, rGeo = new THREE.BufferGeometry(), rPos = new Float32Array(Math.max(RN, 1) * 6), rSeed = []; for (let i = 0; i < RN; i++) rSeed.push([(rnd() - 0.5) * 24, rnd() * 14, (rnd() - 0.5) * 24, 0.8 + rnd() * 0.5]);
rGeo.setAttribute('position', new THREE.BufferAttribute(rPos, 3));
const rain = new THREE.LineSegments(rGeo, noOutline(new THREE.LineBasicMaterial({ color: 0x9ab0d0, transparent: true, opacity: 0.35 }))); rain.frustumCulled = false; rain.visible = STORM; M.add(rain);
const boltMat = noOutline(new THREE.LineBasicMaterial({ color: 0xe8f0ff, transparent: true, opacity: 1 }));
const bolts = []; for (let b = 0; b < 4; b++) { const pts = []; let x = (rnd() - 0.5) * 120, y = 90, z = -60 - rnd() * 80; pts.push(new THREE.Vector3(x, y, z)); while (y > TOP) { x += (rnd() - 0.5) * 9; y -= 4 + rnd() * 6; z += (rnd() - 0.5) * 4; pts.push(new THREE.Vector3(x, y, z)); }
  const l = new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts), boltMat); l.visible = false; M.add(l); bolts.push(l); }
const flashL = new THREE.PointLight(0xc8d8ff, 0, 400, 0.5); flashL.position.set(0, 60, -80); M.add(flashL);
if (STORM) { const shMat = noOutline(new THREE.ShaderMaterial({ transparent: true, depthWrite: false, fog: false, uniforms: { uT: { value: 0 } },
    vertexShader: `varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: NOISE + `varying vec2 vUv; uniform float uT; void main(){ float s = fbm(vec2(vUv.x * 9., vUv.y * 1.5 + uT * .6)); float a = smoothstep(.35, .7, s) * smoothstep(0., .3, vUv.x) * smoothstep(1., .7, vUv.x) * smoothstep(0., .4, vUv.y) * smoothstep(1., .55, vUv.y);
      gl_FragColor = vec4(vec3(.32,.36,.5), a * .2); }` }));
  window.__shafts = shMat; for (let i = 0; i < 7; i++) { const m = new THREE.Mesh(new THREE.PlaneGeometry(40 + rnd() * 50, 90), shMat); const a = (rnd() - 0.5) * 2.6; m.position.set(Math.sin(a) * (160 + rnd() * 80), 40, -Math.cos(a) * (160 + rnd() * 80)); m.lookAt(0, 40, 0); M.add(m); }
  const wet = new THREE.Mesh(new THREE.CircleGeometry(9, 40), noOutline(new THREE.MeshBasicMaterial({ color: 0x8a96c0, transparent: true, opacity: 0.12, depthWrite: false, blending: THREE.AdditiveBlending }))); wet.rotation.x = -Math.PI / 2; wet.position.set(0, TOP + 0.03, WALL_Z - NSTEP * STEP_D - 6); M.add(wet); }
// dust motes or blown sand
const soft = (() => { const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d'); const gr = g.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.35, 'rgba(255,255,255,.35)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c); })();
const DN = 700, dGeo = new THREE.BufferGeometry(), dPos = new Float32Array(DN * 3), dSeed = []; for (let i = 0; i < DN; i++) dSeed.push([(rnd() - 0.5) * 30, rnd() * 4, (rnd() - 0.5) * 30, rnd()]);
dGeo.setAttribute('position', new THREE.BufferAttribute(dPos, 3));
const dust = new THREE.Points(dGeo, new THREE.PointsMaterial({ map: soft, size: DAWN ? 0.05 : 0.04, color: DAWN ? 0xffd8a0 : 0xa0a8d0, transparent: true, opacity: 0.5, depthWrite: false, blending: THREE.AdditiveBlending })); dust.frustumCulled = false; M.add(dust);
// light
const sunL = new THREE.DirectionalLight(DAWN ? 0xffb070 : 0x8890c8, DAWN ? 2.6 : STORM ? 1.5 : 3.0); sunL.position.copy(SUN).multiplyScalar(100); M.add(sunL);
M.add(new THREE.HemisphereLight(DAWN ? 0x8a90c0 : 0x5a5a92, DAWN ? 0x6a3a20 : 0x4a2c28, DAWN ? 1.0 : 1.7));
M.fog = new THREE.Fog(DAWN ? 0xc08a78 : STORM ? 0x232838 : 0x3a3058, DAWN ? 60 : 30, DAWN ? 420 : 300);
// him
const hero = makeHero(gRun); M.add(hero.root);
const strip = (c) => { c.tracks = c.tracks.filter((tr) => !/Hips\.position$/.test(tr.name)); return c; };
const CL = { run: strip(gRun.animations[0]), ledge: gLedge.animations[0], idle: gIdle.animations[0], kneel: gKneel.animations[0], inspect: gInspect.animations[0], shadow: strip(gShadow.animations[0]), walk: strip(gWalk.animations[0]), sprint: strip(gSprint.animations[0]) };
const ACT = Object.fromEntries(Object.entries(CL).map(([k, c]) => { const a = hero.mixer.clipAction(c); a.play(); a.setEffectiveWeight(0); return [k, a]; }));
function pose(ws) { for (const [k, a] of Object.entries(ACT)) { const v = ws[k]; a.setEffectiveWeight(v ? v[0] : 0); if (v) { const d = a.getClip().duration; a.time = v[2] ? Math.min(d - 1e-3, Math.max(0, v[1])) : ((v[1] % d) + d) % d; } } hero.mixer.update(0); }
const camM = new THREE.PerspectiveCamera(38, W / H, 0.05, 900);
const A = M, camA = camM, B = null;
window.SC = { cam: camM, hero };
