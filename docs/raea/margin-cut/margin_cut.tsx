// THE MARGIN, first five seconds (film frames 0 to 149), rebuilt for raea 0.3.1 as a trial. Same sizes, timing, camera and spider rig as
// art/mechanica/films/margin.py; the engraving is a port of art/mechanica/ll.py. Units and axes are the film's: 1 = ten centimetres, z up.
import { readFileSync } from "node:fs";
import { gunzipSync } from "node:zlib";
import { film, onFrame, useFactors, useFrame } from "raea";
import * as T from "three/webgpu";
import * as S from "three/tsl";
import face from "./CG7.ttf";
import score from "./score.wav";
import trimmings from "./trimmings.json";

const { sin, cos, PI, floor, min, max, hypot, abs, sqrt } = Math;
type V3 = [number, number, number];
const W = 1080, H = 1920;
const SC = 0.34, PW = 1.86, PH = 2.1, CUT = 0.36, ZT = 0.5, FX = 6.2, BED = 0.25;
const cl = (x: number, a = 0, b = 1) => min(b, max(a, x));
const sm = (a: number, b: number, x: number) => { const t = cl((x - a) / (b - a)); return t * t * (3 - 2 * t); };
const add = (a: V3, b: V3, k = 1): V3 => [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k];
const sub = (a: V3, b: V3): V3 => add(a, b, -1);
const dot = (a: V3, b: V3) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (a: V3, b: V3): V3 => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const mul = (a: V3, k: number): V3 => [a[0] * k, a[1] * k, a[2] * k];
const unit = (a: V3): V3 => mul(a, 1 / (hypot(...a) + 1e-9));
const mixv = (a: V3, b: V3, t: number): V3 => add(mul(a, 1 - t), b, t);

// soft contact shade under the body: film x, y and strength. raea draws shadows but has no ambient occlusion in this mode
const under = S.uniform(new T.Vector3(0, 0, 0));
// ---- the engraving: the light falling on plain clay decides how wide each cut is; cuts are counted along the surface itself
const GROUND = S.vec3(0.93, 0.875, 0.76), INK = S.vec3(0.085, 0.06, 0.055);
const family = S.Fn(([ph, c, sp]: any) => {
  const g = S.max(S.length(S.vec2(S.dFdx(ph), S.dFdy(ph))), 1e-7).toVar();
  const q = S.exp2(S.floor(S.clamp(S.log2(S.float(1).div(g.mul(sp))), -6, 16))).toVar();
  const s1 = S.float(1).div(g.mul(q)).toVar(), t = S.clamp(s1.div(sp).sub(1), 0, 1).toVar();
  const w1 = s1.div(t.add(1)).mul(c).toVar(), psi = ph.mul(q).toVar(), h = psi.add(0.5);
  const d1 = S.abs(psi.sub(S.round(psi))).mul(s1), d2 = S.abs(h.sub(S.round(h))).mul(s1);
  const f = (w: any, d: any) => S.clamp(w.mul(0.5).sub(d).add(0.5), 0, 1).mul(S.clamp(w.mul(1.6), 0, 1));
  return S.max(f(w1, d1), f(w1.mul(t), d2)).mul(S.step(g, 0.45));
});
type Look = { col?: V3; a?: V3; b?: V3; scale?: number; tone?: number; map?: T.Texture; edge?: boolean; pa?: any; pb?: any; double?: boolean; ground?: boolean };
function engraved({ col = [1, 1, 1], a = [0.42, 0.55, 0.72], b = [0.72, -0.6, 0.35], scale = 1, tone = 0.8, map, edge, pa, pb, double, ground }: Look) {
  const m = new T.MeshStandardNodeMaterial({ roughness: 0.9, metalness: 0, side: double ? T.DoubleSide : T.FrontSide });
  m.colorNode = S.vec3(tone);
  const p = S.positionLocal, A0 = pa ?? S.dot(p, S.vec3(...mul(a, scale))), B0 = pb ?? S.dot(p, S.vec3(...mul(b, scale)));
  const ik = map ? S.texture(map, S.uv()).rgb : S.vec3(...col);
  m.outputNode = S.Fn(() => {
    const dx = S.positionWorld.x.sub(under.x), dy = S.positionWorld.z.negate().sub(under.y);
    const shade = ground ? S.exp(dx.div(0.2).pow2().add(dy.div(0.085).pow2()).negate()).mul(under.z).oneMinus() : S.float(1);
    const raw = S.max(S.dot(S.output.rgb, S.vec3(0.3, 0.5, 0.2)), 0).mul(1.05).mul(shade);
    const t = S.pow(S.clamp(raw.div(raw.mul(0.1).add(1)), 0, 1), 0.8);
    const n = S.mx_noise_float(S.vec3(A0.mul(6), B0.mul(6), 1)), n2 = S.mx_noise_float(S.vec3(A0.mul(60), B0.mul(60), 2));
    const v = S.clamp(t.oneMinus().mul(n.mul(0.2).add(n2.mul(0.2)).add(1)), 0, 1).toVar();
    const A = A0.add(S.mx_noise_float(S.vec3(B0.mul(5), A0.mul(2), 3)).mul(0.006)), B = B0.add(S.mx_noise_float(S.vec3(A0.mul(5), B0.mul(2), 4)).mul(0.006));
    const c1 = S.select(v.lessThan(0.03), 0, S.clamp(v.mul(0.62), 0, 0.86)), c2 = S.clamp(v.sub(0.46).div(0.54), 0, 1).mul(0.62);
    let ln: any = family(A, c1, 8.2).oneMinus().mul(family(B, c2, 8.6).oneMinus()).oneMinus();
    if (edge) { // a sheet of paper has an inked rim: distance to its border in pixels
      const u = S.attribute("rim", "vec2"), d = S.min(S.min(u.x, u.x.oneMinus()).div(S.fwidth(u.x)), S.min(u.y, u.y.oneMinus()).div(S.fwidth(u.y)));
      ln = S.max(ln, S.smoothstep(2, 3.6, d).oneMinus());
    }
    const paper = GROUND.mul(v.mul(0.16).oneMinus()).mul(ik);
    return S.vec4(S.mix(paper, INK, ln), 1);
  })();
  return m;
}
// the outline: the same shape again, a little larger on screen, seen from behind
const outline = (() => {
  const m = new T.MeshBasicNodeMaterial({ side: T.BackSide });
  m.colorNode = INK;
  m.vertexNode = S.Fn(() => {
    const c = S.cameraProjectionMatrix.mul(S.modelViewMatrix).mul(S.vec4(S.positionLocal, 1)).toVar();
    const n = S.cameraProjectionMatrix.mul(S.vec4(S.transformNormalToView(S.normalLocal), 0)).xy.mul(S.vec2(W, H)).toVar();
    return S.vec4(c.xy.add(n.div(S.max(S.length(n), 1e-5)).mul(3.6 * 2).div(S.vec2(W, H)).mul(c.w)), c.zw);
  })();
  return m;
})();

// ---- shapes
function grid(V: V3[], F: number[][], uv?: number[][], rim?: number[][]) {
  const g = new T.BufferGeometry();
  g.setAttribute("position", new T.BufferAttribute(new Float32Array(V.flat()), 3));
  if (uv) g.setAttribute("uv", new T.BufferAttribute(new Float32Array(uv.flat()), 2));
  if (rim) g.setAttribute("rim", new T.BufferAttribute(new Float32Array(rim.flat()), 2));
  g.setIndex(F.flatMap((f) => (f.length === 4 ? [f[0], f[1], f[2], f[0], f[2], f[3]] : f)));
  g.computeVertexNormals();
  return g;
}
function shape(parent: T.Object3D, g: T.BufferGeometry, m: T.Material, line = true) {
  const o = new T.Mesh(g, m); o.castShadow = o.receiveShadow = true; o.frustumCulled = false; parent.add(o);
  if (line) { const q = new T.Mesh(g, outline); q.frustumCulled = false; o.add(q); }
  return o;
}
function box(parent: T.Object3D, size: V3, at: V3, m: T.Material) {
  const o = shape(parent, new T.BoxGeometry(...size), m, false); o.position.set(...at);
  const e = new T.Mesh(new T.BoxGeometry(size[0] + 0.012, size[1] + 0.012, size[2] + 0.012), new T.MeshBasicNodeMaterial({ side: T.BackSide, colorNode: INK } as any));
  o.add(e); return o;
}
// a UV ellipsoid with the original's ribs; poles along z
function ell(c: V3, r: V3, n = 36, fn = (_p: number, _q: number) => 1) {
  const g = new T.SphereGeometry(1, n, n / 2), p = g.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), y = p.getY(i), z = p.getZ(i), ph = Math.acos(cl(y, -1, 1)), q = Math.atan2(-z, x), f = fn(ph, q);
    p.setXYZ(i, c[0] + r[0] * f * x, c[1] - r[1] * f * z, c[2] + r[2] * f * y);
  }
  g.computeVertexNormals(); return g;
}
function cone(a: V3, b: V3, r0: number, r1: number, n = 12) {
  const g = new T.CylinderGeometry(r1, r0, hypot(...sub(b, a)), n, 4);
  g.applyQuaternion(new T.Quaternion().setFromUnitVectors(new T.Vector3(0, 1, 0), new T.Vector3(...unit(sub(b, a)))));
  return g.translate(...mixv(a, b, 0.5));
}

const raw = gunzipSync(readFileSync(`${process.cwd()}/page.rgba.gz`));
const page = new T.DataTexture(new Uint8Array(raw), 1674, 1890, T.RGBAFormat);
page.colorSpace = T.SRGBColorSpace; page.minFilter = T.LinearMipmapLinearFilter; page.magFilter = T.LinearFilter; page.generateMipmaps = true; page.anisotropy = 8; page.needsUpdate = true;

class Strip {
  o: T.Mesh;
  constructor(parent: T.Object3D, m: T.Material, public n = 90, public rows = 6) {
    const V: V3[] = [], uv: number[][] = [], rim: number[][] = [], F: number[][] = [], k = rows + 1;
    for (let i = 0; i <= n; i++) for (let j = 0; j < k; j++) { V.push([0, 0, 0]); uv.push([(PW - CUT + (CUT * j) / rows) / PW, i / n]); rim.push([j / rows, i / n]); }
    for (let i = 0; i < n; i++) for (let j = 0; j < rows; j++) F.push([i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j]);
    this.o = shape(parent, grid(V, F, uv, rim), m, false);
  }
  set(P: V3[], Wd: V3[], cup: number[]) {
    const a = this.o.geometry.attributes.position, k = this.rows + 1;
    for (let i = 0; i <= this.n; i++) {
      const t = sub(P[min(i + 1, this.n)], P[max(i - 1, 0)]), N = unit(cross(Wd[i], t));
      for (let j = 0; j < k; j++) { const q = j / this.rows - 0.5, v = add(add(P[i], Wd[i], q * CUT), N, cup[i] * 4 * q * q); a.setXYZ(this.n * 0 + i * k + j, ...v); }
    }
    a.needsUpdate = true; this.o.geometry.computeVertexNormals();
  }
}

// ---- the spider (anansi.py)
const HIPS = [0.19, 0.12, 0.05, -0.015], RAD = [0.03, 0.03, 0.027, 0.022, 0.0165, 0.0115, 0.0055];
const REST = [[0.62, 0.34], [0.26, 0.52], [-0.16, 0.52], [-0.56, 0.36]];
class Spider {
  root = new T.Group(); abp = new T.Group(); legs: { o: T.Mesh; jn: T.Mesh }[][] = [];
  constructor(world: T.Object3D, body: T.Material, dark: T.Material, eye: T.Material) {
    const { root, abp } = this; world.add(root); root.add(abp); abp.position.set(-0.07, 0, 0.01);
    const tail = new T.Group(); tail.position.set(0.07, 0, -0.01); abp.add(tail);
    shape(root, ell([0.1, 0, 0], [0.15, 0.118, 0.08], 44, (p, q) => 1 + 0.05 * cos(8 * q) * sin(p) ** 3), body);
    shape(root, ell([0.205, 0, 0.022], [0.075, 0.075, 0.06]), body);
    shape(root, ell([-0.055, 0, 0], [0.042, 0.034, 0.034], 20), dark);
    shape(tail, ell([-0.265, 0, 0.055], [0.225, 0.165, 0.155], 64, (p, q) => 1 + 0.018 * cos(14 * q) * sin(p) ** 2), body);
    for (let k = 0; k < 5; k++) {
      const a = -0.4 + 0.075 * k, rr = sqrt(max(0, 1 - ((a + 0.265) / 0.225) ** 2));
      const pts = Array.from({ length: 40 }, (_, i) => { const t = -1.9 + (3.8 * i) / 39; return new T.Vector3(a, 0.169 * rr * sin(t), 0.055 + 0.159 * rr * cos(t)); });
      shape(tail, new T.TubeGeometry(new T.CatmullRomCurve3(pts), 60, 0.0055, 8), eye, false);
    }
    for (const [a, b, c, r] of [[0.268, 0.018, 0.052, 0.0155], [0.25, 0.045, 0.055, 0.011], [0.225, 0.03, 0.083, 0.01], [0.215, 0.06, 0.07, 0.0095]])
      for (const k of [-1, 1]) shape(root, ell([a, k * b, c], [r, r, r], 14), eye, false);
    for (const k of [-1, 1]) {
      shape(root, cone([0.255, k * 0.026, -0.005], [0.292, k * 0.03, -0.062], 0.026, 0.02), body);
      shape(root, cone([0.292, k * 0.03, -0.062], [0.283, k * 0.012, -0.105], 0.011, 0.002), dark);
      const P: V3[] = [[0.22, k * 0.06, -0.02], [0.3, k * 0.1, 0.015], [0.37, k * 0.085, -0.03], [0.395, k * 0.06, -0.085]];
      for (let i = 0; i < 3; i++) shape(root, cone(P[i], P[i + 1], 0.017, 0.014), body);
      shape(tail, cone([-0.48, k * 0.022, 0.045], [-0.525, k * 0.03, 0.03], 0.016, 0.006), dark);
    }
    for (let i = 0; i < 8; i++) this.legs.push(Array.from({ length: 6 }, (_, j) => {
      const r0 = RAD[j], r1 = RAD[j + 1] * 0.86, bl = j === 1 || j === 3 ? 0.22 : 0.05;
      const pr = Array.from({ length: 15 }, (_, q) => { const t = q / 14; return new T.Vector2((r0 * (1 - t) + r1 * t) * (1 + bl * sin(PI * min(1, t * 1.25)) ** 2) * (q % 14 ? 1 : 0.7), t); });
      const g = new T.LatheGeometry(pr, 14).rotateX(PI / 2);
      return { o: shape(world, g, j % 2 ? body : dark), jn: shape(world, ell([0, 0, 0], [RAD[j] * 1.12, RAD[j] * 1.12, RAD[j] * 1.12], 14), dark) };
    }));
  }
  pose(loc: V3, f: V3, u: V3, tips: V3[], flat = 1, lift = 0.42) {
    f = unit(f); u = unit(sub(u, mul(f, dot(u, f)))); const sd = cross(u, f);
    const basis = (x: V3, y: V3, z: V3) => new T.Matrix4().makeBasis(new T.Vector3(...x), new T.Vector3(...y), new T.Vector3(...z));
    this.root.position.set(...loc); this.root.quaternion.setFromRotationMatrix(basis(f, sd, u)); this.root.scale.set(SC, SC, SC * max(flat, 0.012));
    tips.forEach((t, i) => {
      const k = i < 4 ? 1 : -1, j = i % 4, hip = add(loc, add(add(mul(f, HIPS[j]), sd, k * 0.085), u, -0.012 * flat), SC);
      const d = sub(t, hip), L = hypot(...d), dh = unit(sub(d, mul(u, dot(d, u)))), lf = lift * flat;
      let kn = add(add(hip, d, 0.36), u, lf * L * 1.05), pt = add(add(hip, d, 0.46), u, lf * L), ti = add(add(hip, d, 0.78), u, lf * L * 0.4);
      if (flat < 0.5) { const sw = mul(f, 0.1 * (j < 2 ? 1 : -1) * L * (1 - 2 * flat)); kn = add(kn, sw); pt = add(pt, sw); ti = add(ti, sw, 0.4); }
      const P = [hip, add(hip, dh, 0.05 * SC), kn, pt, ti, add(add(t, sub(ti, t), 0.3), u, 0.012 * SC * flat), t];
      for (let q = 0; q < 6; q++) {
        const a = P[q], D = sub(P[q + 1], a), l = hypot(...D) + 1e-9, z = mul(D, 1 / l), c = cross(u, z), x = hypot(...c) > 1e-4 ? unit(c) : f, y = cross(z, x), { o, jn } = this.legs[i][q];
        o.quaternion.setFromRotationMatrix(basis(x, y, z)); o.position.set(...a); o.scale.set(SC, SC * max(flat, 0.05), l);
        jn.position.set(...a); jn.scale.set(SC, SC, SC * max(flat, 0.05));
      }
    });
  }
}
function gait(s: number, frame: (d: number) => [V3, V3, V3], stride: number, lift: number) {
  const duty = 0.68;
  return Array.from({ length: 8 }, (_, i): V3 => {
    const k = i < 4 ? 1 : -1, j = i % 4, ph = ((j + (i >= 4 ? 1 : 0)) % 2 === 0 ? 0 : 0.5) + 0.045 * j, x = s / stride + ph, n = floor(x), fr = x - n;
    const at = (n: number) => { const [p, f0, u0] = frame((n - ph + duty / 2) * stride), f = unit(f0), sd = cross(unit(u0), f); return add(add(p, f, REST[j][0] * SC), sd, k * REST[j][1] * SC); };
    if (fr < duty) return at(n);
    let w = (fr - duty) / (1 - duty); w = w * w * (3 - 2 * w); return add(mixv(at(n), at(n + 1), w), frame(s)[2], lift * SC * sin(PI * w));
  });
}
const wob = (f: number): V3 => [0.6 * sin(f * 0.043) + 0.4 * sin(f * 0.097), 0.6 * sin(f * 0.051 + 1) + 0.4 * sin(f * 0.083 + 2), 0.6 * sin(f * 0.039 + 3) + 0.4 * sin(f * 0.109)];
const ramp01 = (n: number) => Array.from({ length: n + 1 }, (_, i) => i / n);

function Scene() {
  const world = new T.Group(); world.rotation.x = -PI / 2; // z up
  const at = (p: V3) => new T.Vector3(p[0], p[2], -p[1]);
  const camera = new T.PerspectiveCamera(50, W / H, 0.05, 60);
  const spot = (p: V3, to: V3, power: number, size: number, n: number, map = 1024) => {
    for (let i = 0; i < n; i++) {
      const a = (2 * PI * (i + 0.5)) / n, l = new T.SpotLight("#fff", (power / PI / n) * KEY, 0, 1.35, 0.55, 2), off = n > 1 ? size * 0.34 : 0;
      l.position.copy(at([p[0] + cos(a) * off, p[1] + sin(a) * off, p[2]])); l.target.position.copy(at(to));
      l.castShadow = true; l.shadow.mapSize.set(map, map); l.shadow.camera.near = 0.3; l.shadow.camera.far = 14; l.shadow.bias = -0.0006; l.shadow.normalBias = 0.006; l.shadow.radius = 5;
      lights.add(l, l.target);
    }
  };
  const lights = new T.Group(), KEY = 1.85;
  spot([-2.4, -2.2, 4.6], [0.2, 0, 0.4], 250, 1, 4); spot([1.5, -2, 2.1], [4.2, -0.3, 0.1], 120, 1.1, 4); spot([FX - 2.7, -3.9, 3.9], [FX, -0.1, 0.95], 360, 1.1, 2);
  lights.add(new T.AmbientLight("#fff", 0.32 * PI * 0.45));

  const q = S.uv().mul(S.vec2(PW, PH)), pa = q.x.mul(1.3).add(q.y.mul(0.9)), pb = q.x.mul(1.1).sub(q.y.mul(1.2));
  const sheetM = engraved({ map: page, a: [0.72, 0.62, 0.3], b: [0.7, -0.72, 0.2], scale: 2.2, tone: 0.93, edge: true, double: true });
  const stripM = engraved({ ground: true, map: page, pa, pb, tone: 0.95, edge: true, double: true });
  const edgeM = engraved({ col: [1, 0.985, 0.94], a: [0.02, 0.03, 8], b: [0.7, 0.7, 0.1], tone: 0.85 });
  const wood = engraved({ col: [0.74, 0.59, 0.41], a: [0.1, 1, 0.45], b: [1, 0.14, 0.2], scale: 1.5, tone: 0.52 });
  const bedM = engraved({ col: [0.8, 0.6, 0.4], a: [0.12, 0.9, 0.55], b: [1, 0.2, 0.4], scale: 1.8, tone: 0.55 });
  const steel = engraved({ col: [0.86, 0.9, 0.93], a: [0.3, 0.9, 0.75], b: [0.9, 0.2, -0.6], scale: 3, tone: 0.62 });
  const handle = engraved({ col: [0.52, 0.26, 0.16], a: [0.3, 0.4, 1], b: [1, 0.4, 0.1], scale: 3, tone: 0.38 });
  const gold = engraved({ col: [0.985, 0.7, 0.2], a: [1, 0.35, 0.45], b: [0.2, 0.9, -0.6], scale: 0.9, tone: 0.86 });
  const gdk = engraved({ col: [0.62, 0.36, 0.08], a: [1, 0.3, 0.4], b: [0.2, 1, 0.5], scale: 1.2, tone: 0.4 });
  const eyeM = engraved({ col: [0.08, 0.05, 0.04], tone: 0.02 });

  const table = shape(world, new T.BoxGeometry(26, 9, 0.2), wood, false); table.position.set(5, 1.5, -0.1);
  const x0 = -PW + CUT, sheet = shape(world, grid([[x0, -PH / 2, 0], [0, -PH / 2, 0], [0, PH / 2, 0], [x0, PH / 2, 0]], [[0, 1, 2, 3]], [[0, 0], [-x0 / PW, 0], [-x0 / PW, 1], [0, 1]], [[0, 0], [1, 0], [1, 1], [0, 1]]), sheetM, false);
  sheet.position.z = ZT + 0.004;
  box(world, [PW - CUT, PH, ZT], [x0 / 2, 0, ZT / 2], edgeM); box(world, [CUT, PH, ZT - 0.012], [CUT / 2, 0, (ZT - 0.012) / 2], edgeM); box(world, [3.5, 2.7, BED], [FX, 0.45, BED / 2], bedM);

  const knife = new T.Group(); world.add(knife); knife.rotation.x = -0.34;
  const B = [[0, 0], [0.05, 0.1], [0.26, 0.62], [0.26, 1.25], [-0.02, 1.25], [-0.02, 0.3]];
  const bv = [-1, 1].flatMap((s) => B.map(([y, z], i): V3 => [s * 0.012 * (i === 0 || i === 5 ? 0 : 1), y, z]));
  const blade = grid(bv, [...[1, 2, 3, 4].map((i) => [0, i + 1, i]), ...[1, 2, 3, 4].map((i) => [6, 6 + i, 7 + i]), ...[0, 1, 2, 3, 4, 5].map((i) => [i, (i + 1) % 6, 6 + ((i + 1) % 6), 6 + i])]);
  const flatBlade = blade.toNonIndexed(); flatBlade.computeVertexNormals(); shape(knife, flatBlade, steel, false); knife.add(new T.Mesh(blade, outline));
  const lathe = (p: number[][], m: T.Material, y: number, z: number) => shape(knife, new T.LatheGeometry(p.map(([a, b]) => new T.Vector2(a, b)), 32).rotateX(PI / 2), m).position.set(0, y, z);
  lathe([[0, 0], [0.1, 0], [0.115, 0.1], [0.095, 0.5], [0.12, 1.1], [0, 1.16]], handle, 0.12, 1.18); lathe([[0, 0], [0.108, 0], [0.112, 0.1], [0, 0.1]], steel, 0.12, 1.12);

  const mine = new Strip(world, stripM);
  for (const t of trimmings as { P: V3[]; W: V3 }[]) new Strip(world, stripM, 40).set(t.P, t.P.map(() => t.W), t.P.map(() => 0.012));
  const him = new Spider(world, gold, gdk, eyeM);

  onFrame((f: number) => {
    const cut = f < 92, n = 90, u = ramp01(n), w = mul(wob(f), 0.006), lens = cut ? 36 : 56, t2 = (f - 92) / 78, e = sm(40, 70, f);
    const p: V3 = cut ? [0.55 + 0.35 * e + w[0], -1.15 - 0.35 * e, ZT + 1.55 + w[2]] : [3.5 + 0.12 * t2 + w[0], -1.55 + 0.1 * t2, 0.72 - 0.16 * t2 + w[2] * 0.6];
    camera.fov = (2 * Math.atan(18 / lens) * 180) / PI; camera.position.copy(at(p)); camera.lookAt(at(cut ? [0.1 + 0.55 * e, 0.08, ZT - 0.3 * e] : [3.68, -0.33, 0.1])); camera.updateProjectionMatrix();
    under.value.set(3.61, -0.4, 0.85 * sm(118, 150, f));
    const yb = -0.33 + f * 0.0405; knife.position.set(0, yb, ZT - 0.02); knife.visible = cut;
    if (cut) { // the strip comes away behind the knife, then slides off the pile
      const fall = max(0, f - 46), P: V3[] = [], Wd: V3[] = [], cup: number[] = [], th = min(1.45, (fall / 30) ** 1.6 * 1.6), dx = 0.018 * fall + 0.001 * fall ** 1.6, dz = -0.5 * 0.0109 * 3.2 * fall ** 2 * 0.42;
      for (const s of u) {
        const y = -PH / 2 + PH * s, c = cl((yb - y) / 0.55), gx = 0.05 * c ** 1.5 + 0.1 * c ** 3 * min(1, f / 40), lift = 0.1 * cl((yb - y - 0.15) / 0.9) ** 2 * (1 - cl(fall / 10) * 0.6);
        P.push([CUT / 2 + gx + dx + 0.05 * sin(s * 3 + f * 0.12) * min(1, fall / 14), y, max(ZT + 0.006 + lift + dz + 0.05 * sin(s * 5 + f * 0.2) * min(1, fall / 12), 0.02 + 0.03 * s)]);
        const tl = -0.25 * c - th * (1 - cl((0.1 - (ZT + dz)) / 0.3)); Wd.push([cos(tl), 0, sin(tl)]); cup.push(0.01 + 0.02 * c);
      }
      mine.set(P, Wd, cup);
      const i = floor(((0.05 + PH / 2) / PH) * n), t = unit(sub(P[i + 2], P[i - 2])); let up = cross(Wd[i], t); if (!(up[2] > 0 || fall > 20)) up = mul(up, -1);
      const tips = [1, -1].flatMap((k) => REST.map((o) => { const j = i + ((o[0] * SC * 0.98) / PH) * n, j0 = floor(cl(j, 0, n - 1)), a = add(P[j0], sub(P[j0 + 1], P[j0]), j - j0); return add(add(a, Wd[j0], -k * o[1] * SC * 0.93), cross(Wd[j0], t), 0.015); }));
      him.pose(add(P[i], up, 0.018), t, up, tips, 0);
    } else { // on the table: legs draw in, the back comes up off the paper
      const d = 0.606, fl = sm(112, 152, f), zz = (x: number) => 0.012 + (BED + 0.004) * sm(3.7, 4.34, x);
      const G = u.map((s): V3 => { const x = 3.05 + 2.1 * s, L = cl((x - 4.72) / 0.43); return [x - 0.16 * L ** 2.2, -0.35, max(zz(x), 0.01) + 0.34 * L ** 1.7 + 0.004]; });
      mine.set(G, G.map((): V3 => [0, 1, 0]), G.map(() => 0.006));
      const fr = (q: number): [V3, V3, V3] => { const x = 3.05 + q; return [[x, -0.35, zz(x) + 0.012], [0.02, 0, zz(x + 0.01) - zz(x - 0.01)], [0, 0, 1]]; };
      const [p, fw, up] = fr(d), T1 = gait(d, fr, 0.3, 0.24), T0 = [1, -1].flatMap((k) => REST.map((o) => add(p, [o[0] * SC, k * o[1] * SC * 0.93, 0])));
      const tips = T1.map((t, i) => { const q = sm(96 + 3 * i, 122 + 3 * i, f); return add(mixv(T0[i], t, q), [0, 0, 0.05 * sin(PI * q)]); });
      const h = 0.03 + (0.105 + 0.02 * sin((f - 150) * 0.25) * Math.exp(-max(0, f - 150) / 14)) * fl, bob = 0.013 * sin((d / 0.3) * 4 * PI) * 0;
      him.pose(add(p, [0, 0, h + bob - 0.02]), fw, up, tips, fl, 0.46);
    }
  });
  return (<>{camera}{lights}{world}</>);
}

function Caption() {
  const f = useFrame(), on = () => (f() >= 10 && f() < 86 ? cl((f() - 9) / 7) * cl((86 - f()) / 7) : 0);
  const line = (glow: boolean) => ({ position: "absolute", left: 0, width: W, top: 1356, "text-align": "center", "font-family": "Cormorant Garamond Light", "font-size": "108px", "line-height": "110px", color: "#f5f2eb",
    "text-shadow": glow ? "0 0 52px rgba(0,0,0,.95), 0 0 30px rgba(0,0,0,.8)" : "0 0 9px #000, 0 0 7px #000, 0 0 5px #000, 0 0 4px #000" }) as any;
  const words = () => (<>They cut him<br />off the <span style={{ color: "#e9c46a" }}>edge.</span></>);
  return (<div style={{ position: "absolute", inset: 0, opacity: on() }}><div style={line(true)}>{words()}</div><div style={line(false)}>{words()}</div></div>);
}
// the press: vignette and a little paper grain, as the film's own finish
const press = (picture: any) => S.Fn(() => {
  const d = S.length(picture.uv.sub(0.5).mul(S.vec2(1.5, 1.25))), v = S.pow(S.clamp(d.sub(0.25), 0, 1), 1.6).mul(0.34).oneMinus();
  const shown = picture.rgb.mul(v).add(S.mx_noise_float(S.vec3(picture.uv.mul(S.vec2(W / 2, H / 2)), 7)).mul(0.018));
  return S.clamp(shown, 0, 1);
})();
export default film({ width: W, height: H, fps: 30, frames: 150, fonts: [face], view: () => (<><Scene /><effect shader={press as any} /><Caption /><sound src={score} /></>) });
