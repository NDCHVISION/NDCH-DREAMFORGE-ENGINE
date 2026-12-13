// THE CIRCUIT pre-render gate (CIRCUIT_QUALITY.md). Proves a scene's hero and cameras are clean before any plate render.
//
//   node qc_circuit.mjs <scene.html>          (serve this folder first: python3 -m http.server 8765)
//
// Writes qc/<scene>.qc.json with the scene file's SHA-256 and every check. render_realms.mjs refuses to render plates
// (any side >= 1080 px) unless that report passed for the scene as it is now: change the scene, run this again.
//
// Checks (the numbers are the rules, not suggestions):
//   Q1 load      the scene loads with no page errors and exposes window.QC
//   Q2 scale     the hero is a real person's height (QC.height, default 1.6-2.0 m); Mixamo comes in centimetres
//   Q3 footing   his feet sit on what he stands on: lowest foot bone (ankle, or toe joint when he is up on his toes)
//                0.0-0.30 m above his root, every sample; a scene that
//                exposes QC.ground(x, z, y) (the surface plus ankle height) is measured against that instead (-0.05 to 0.30 m)
//   Q4 snaps     no bone moves more than 0.35 m between frames at 24 fps inside a shot (cuts excepted): no pose pops,
//                no facing flips, no teleports, no skipped poses
//   Q5 solids    his hips never cross a barrier (glass, walls, rails) away from its real openings
//   Q6 framing   every shot whose camera aims at him keeps his head or hips in frame in >= 80% of samples; a shot that
//                deliberately leaves him (a reveal) is listed in QC.reveals with its reason
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { existsSync } from 'node:fs';
import { basename } from 'node:path';
const NPM_TOOLS = '/opt/npm-tools/node_modules/playwright/index.mjs';
const { chromium } = await import(process.env.PW_MODULE || (existsSync(NPM_TOOLS) ? NPM_TOOLS : 'playwright'));
const scene = process.argv[2];
if (!scene) { console.error('usage: node qc_circuit.mjs <scene.html>'); process.exit(2); }
const sha = createHash('sha256').update(readFileSync(scene)).digest('hex');
const launch = { args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] };
const CHROME = process.env.CHROME || (existsSync('/usr/bin/google-chrome') ? '/usr/bin/google-chrome' : '');
if (CHROME) launch.executablePath = CHROME;
const b = await chromium.launch(launch);
const pg = await b.newPage({ viewport: { width: 270, height: 480 } });
const errors = []; pg.on('pageerror', (e) => errors.push(e.message));
await pg.goto(`http://127.0.0.1:${process.env.PORT || 8765}/${scene}?w=270&h=480`);
await pg.waitForFunction(() => window.READY === true, null, { timeout: 300000 });
const res = await pg.evaluate(() => {
  const QC = window.QC; if (!QC) return { noQC: true };
  const Vec3 = QC.hero.position.constructor, V = () => new Vec3();
  const bones = []; QC.hero.traverse((o) => { if (o.isBone) bones.push(o); });
  const find = (re) => bones.find((o) => re.test(o.name));
  const hips = find(/Hips$/), head = find(/Head$/), feet = [find(/LeftFoot$/), find(/RightFoot$/)].filter(Boolean);
  const toes = [find(/LeftToeBase$/), find(/RightToeBase$/)].filter(Boolean);   // a foot up on its toes is still on the stone (stair climbing)
  const isCut = (a, c) => QC.shots.some((s) => s.cut && s.t0 > a && s.t0 <= c);
  const out = { height: 0, footing: [], snaps: [], solids: [], maxSnap: 0 };
  // Q2 scale (bind pose bounding box at the first moment of his day)
  QC.pose(QC.start + 1); QC.hero.updateMatrixWorld(true);
  { let lo = Infinity, hi = -Infinity; for (const bn of bones) { const p = bn.getWorldPosition(V()); lo = Math.min(lo, p.y); hi = Math.max(hi, p.y); }
    out.height = +(hi - lo + 0.12).toFixed(2); }   // head-top to sole is ~0.12 m beyond the head and foot bones
  // Q3-Q5 walk his whole day at 24 fps
  let prev = null, prevT = 0, prevHips = null;
  for (let f = Math.ceil(QC.start * 24); f < QC.end * 24; f++) {
    const t = f / 24; QC.pose(t); QC.hero.updateMatrixWorld(true);
    const cur = bones.map((bn) => bn.getWorldPosition(V()));
    if (prev && !isCut(prevT, t)) { let m = 0, wi = 0; cur.forEach((p, i) => { const d = p.distanceTo(prev[i]); if (d > m) { m = d; wi = i; } });
      out.maxSnap = Math.max(out.maxSnap, m); if (m > 0.35) out.snaps.push(`${t.toFixed(3)}s ${m.toFixed(2)} m (${bones[wi].name})`); }
    if (f % 6 === 0) { let foot, what = 'root';
      if (QC.ground) { what = 'ground'; foot = Math.min(...feet.map((o) => { const p = o.getWorldPosition(V()); return p.y - QC.ground(p.x, p.z, p.y); }),
          ...toes.map((o) => { const p = o.getWorldPosition(V()); return p.y - (QC.ground(p.x, p.z, p.y) - 0.076); })); }   // the toe joint sits 0.024 m above the sole (measured on the stair clip), the ankle ~0.10   // scenes with stairs and slopes: feet against what they stand on
      else foot = Math.min(...feet.map((o) => o.getWorldPosition(V()).y)) - QC.hero.position.y;
      if (foot < (QC.ground ? -0.05 : 0) || foot > 0.3) out.footing.push(`${t.toFixed(2)}s foot ${foot.toFixed(2)} m from ${what}`); }
    const hp = hips.getWorldPosition(V());
    if (prevHips && !isCut(prevT, t)) for (const br of QC.barriers || []) if (br.crossed(prevHips, hp)) out.solids.push(`${t.toFixed(2)}s through ${br.name}`);
    prev = cur; prevT = t; prevHips = hp;
  }
  return out; });
let framing = [];
if (!res.noQC) {
  // Q6 framing: render each aimed shot at 5 moments and project his head and hips
  framing = await pg.evaluate(() => { const QC = window.QC, Vec3 = QC.hero.position.constructor; const out = [];
    let hips, head; QC.hero.traverse((o) => { if (o.isBone && !hips && /Hips$/.test(o.name)) hips = o; if (o.isBone && !head && /Head$/.test(o.name)) head = o; });
    for (const s of QC.shots) { if (!s.aims) continue;
      if (QC.reveals && QC.reveals[s.name]) { if (String(QC.reveals[s.name]).length < 12) out.push(`${s.name}: a reveal needs a real reason`); continue; }
      let inF = 0, n = 0;
      for (let k = 0; k < 5; k++) { const t = s.t0 + (s.t1 - s.t0) * (0.1 + 0.8 * k / 4); window.renderAt(t);
        n++;
        const ok = [head, hips].some((o) => { const p = o.getWorldPosition(new Vec3()).project(QC.cam()); return Math.abs(p.x) <= 1 && Math.abs(p.y) <= 1 && p.z < 1; });
        if (ok) inF++; }
      if (inF / n < 0.8) out.push(`${s.name} (${s.t0.toFixed(1)}-${s.t1.toFixed(1)}s): him in frame ${inF}/${n}`); }
    return out; });
}
await b.close();
const checks = res.noQC ? { Q1: ['scene exposes no window.QC'] } : {
  Q1: errors,
  Q2: res.height >= 1.6 && res.height <= 2.0 ? [] : [`hero ${res.height} m tall`],
  Q3: res.footing.slice(0, 20),
  Q4: res.snaps.slice(0, 20),
  Q5: res.solids.slice(0, 20),
  Q6: framing,
};
const pass = Object.values(checks).every((v) => v.length === 0);
const report = { scene, sha256: sha, pass, when: new Date().toISOString(), height: res.height, maxSnapM: res.maxSnap && +res.maxSnap.toFixed(3), checks };
mkdirSync('qc', { recursive: true }); writeFileSync(`qc/${basename(scene, '.html')}.qc.json`, JSON.stringify(report, null, 2) + '\n');
for (const [k, v] of Object.entries(checks)) console.log(`${k} ${v.length ? 'FAIL' : 'ok'}${v.length ? '\n  ' + v.join('\n  ') : ''}`);
console.log(pass ? 'PASS' : 'FAIL', `qc/${basename(scene, '.html')}.qc.json`);
process.exit(pass ? 0 : 1);
