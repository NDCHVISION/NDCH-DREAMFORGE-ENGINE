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
//   (added 2026-12-14 after the owner caught, in the REALMS 002 render: feet through the stair treads, a walk through a
//    solid wall and an open door, a crank wound with the hand nowhere near it, a white-out on entering the stairwell)
//   Q7 bodies    no part of him is inside a solid: every box-shaped solid in the scene (steps, jambs, doors, mullions,
//                cases, posts) is tested against his feet, toes, legs, hips, chest, head, arms and hands, each with the
//                body's own thickness, every 4th frame. A box he may be inside is named in QC.passable(mesh) with a reason
//   Q8 contact   a move that handles something puts the hand on it: every QC.contacts entry ({ name, t0, t1, bone, target(),
//                max }) holds the named bone within max (default 0.10 m) of the target through its window
//   Q9 doors     he passes a door only when it is open: every QC.doors entry ({ name, at(), radius, open(t), min }) needs
//                open(t) >= min (default 0.6) whenever his hips are within radius of the doorway
//   Q10 exposure no white-out, black-out or unreadably dark stretch (mean luma < 0.05 and 90% of pixels < 0.08, for 1.5 s): frames every 0.75 s (fades and dips into cuts excepted, QC.darkOK windows too)
//                must have under 25% of pixels near white and under 90% near black
//   Q12 through  between frames his hips, chest and head never cross a mesh of the set, glass included (geometry, not intent),
//                and one foot or the other always has a surface under it (no standing on air)
//   Q11 lens     the camera is never pressed against the set, and the set never hides him: every 0.25 s, 35 rays through
//                the frame (glass and him excluded, both faces of every surface counted) may not have 40% or more hit within
//                0.4 m, nor 80% within 1.0 m (a frame filled by a door leaf); and in a shot aimed at him, a wall or door may not hide both his head and hips for 0.5 s or more.
//                (002's first render entered the stair with the frame filled by the open door leaf: a blank pale frame)
//   Q13 himself  his arms never go through his own chest, and the camera never goes through him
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
  const out = { height: 0, footing: [], snaps: [], solids: [], maxSnap: 0, bodies: [], contacts: [], doors: [] };
  // Q7: every box-shaped solid (incl. each instance of an instanced box), tested in its own frame against his body points
  const Mat4 = QC.hero.matrixWorld.constructor, heroParts = new Set(); QC.hero.traverse((o) => heroParts.add(o));
  const boxMeshes = []; if (QC.scene) QC.scene.traverse((o) => { if (!(o.isMesh || o.isInstancedMesh) || heroParts.has(o) || !o.geometry || o.geometry.type !== 'BoxGeometry') return;
    const m = o.material; if (!m || (Array.isArray(m) ? m[0] : m).transparent || (QC.passable && QC.passable(o))) return; o.geometry.computeBoundingBox(); boxMeshes.push(o); });
  const BODY = [[/(LeftToeBase|RightToeBase)$/, -0.01], [/(LeftFoot|RightFoot)$/, -0.01],   // feet may stand ON a surface: they fail only 1 cm into it
    [/(LeftLeg|RightLeg)$/, 0.06], [/(LeftUpLeg|RightUpLeg)$/, 0.08],
    [/Hips$/, 0.12], [/Spine2$/, 0.13], [/Head$/, 0.1], [/(LeftArm|RightArm)$/, 0.05], [/(LeftForeArm|RightForeArm)$/, 0.04], [/(LeftHand|RightHand)$/, 0.03]];
  const bodyPts = []; for (const [re, r] of BODY) for (const bn of bones) if (re.test(bn.name)) bodyPts.push([bn, r]);
  const inv = new Mat4(), mi = new Mat4(), lp = V(), wp = V();
  const insideAny = () => { for (const o of boxMeshes) { const bb = o.geometry.boundingBox, n = o.isInstancedMesh ? o.count : 1;
      for (let i = 0; i < n; i++) { if (o.isInstancedMesh) { o.getMatrixAt(i, mi); mi.premultiply(o.matrixWorld); } else mi.copy(o.matrixWorld);
        if (Math.abs(mi.determinant()) < 1e-9) continue;   // a collapsed (hidden) solid
        { const c = wp.setFromMatrixPosition(mi), rad = bb.min.distanceTo(bb.max) * mi.getMaxScaleOnAxis() / 2 + Math.hypot(bb.max.x + bb.min.x, bb.max.y + bb.min.y, bb.max.z + bb.min.z) / 2 + 3;
          if (c.distanceTo(QC.hero.position) > rad) continue; }   // far from him: skip
        inv.copy(mi).invert();
        for (const [bn, r] of bodyPts) { lp.copy(bn.getWorldPosition(wp)).applyMatrix4(inv);
          if (lp.x > bb.min.x - r && lp.x < bb.max.x + r && lp.y > bb.min.y - r && lp.y < bb.max.y + r && lp.z > bb.min.z - r && lp.z < bb.max.z + r)
            return `${bn.name.replace(/^mixamorig:?/, '')} inside ${o.name || o.geometry.type + (o.isInstancedMesh ? ' #' + i : '')}`; } } } return null; };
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
    if (f % 4 === 0 && boxMeshes.length) { if (QC.world) { QC.world(t); QC.pose(t); } QC.scene.updateMatrixWorld(true);   // moving solids (doors, the ship) where they are at t
      const hit = insideAny(); if (hit) out.bodies.push(`${t.toFixed(2)}s ${hit}`); }
    if (f % 2 === 0) for (const c of QC.contacts || []) if (t >= c.t0 && t <= c.t1) { const bn = find(new RegExp(c.bone + '$'));
      const d = bn.getWorldPosition(V()).distanceTo(c.target(t)); if (d > (c.max || 0.10)) out.contacts.push(`${t.toFixed(2)}s ${c.name}: ${c.bone} ${d.toFixed(2)} m from it`); }
    const hp = hips.getWorldPosition(V());
    for (const d of QC.doors || []) { const a = d.at(t); if (Math.hypot(hp.x - a.x, hp.z - a.z) < (d.radius || 0.7) && Math.abs(hp.y - a.y) < 2.5 && d.open(t) < (d.min || 0.6))
      out.doors.push(`${t.toFixed(2)}s through ${d.name} while it is ${Math.round(100 * d.open(t))}% open`); }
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
// Q10 exposure: whole frames, every 1.5 s, at the QC size
let exposure = [];
if (!res.noQC) exposure = await pg.evaluate(async () => { const QC = window.QC, out = [];
  const dip = (t) => QC.shots.some((s) => /fade|dip|flash|flare|strike/.test(s.into || '') && Math.abs(t - s.t0) < 0.6) || (QC.darkOK || []).some(([a, b]) => t >= a && t <= b);
  const lum = (u) => new Promise((ok) => { const im = new Image(); im.onload = () => { const c = document.createElement('canvas'); c.width = 90; c.height = 160; const x = c.getContext('2d');
    x.drawImage(im, 0, 0, 90, 160); const d = x.getImageData(0, 0, 90, 160).data; let hi = 0, lo = 0, wash = 0, sum = 0, n = d.length / 4; const hist = new Array(64).fill(0);
    for (let i = 0; i < d.length; i += 4) { const L = (d[i] * 0.3 + d[i + 1] * 0.59 + d[i + 2] * 0.11) / 255; if (L > 0.92) hi++; if (L < 0.04) lo++; if (L > 0.8) wash++; sum += L; hist[Math.min(63, Math.floor(L * 64))]++; }
    let acc = 0, p90 = 1; for (let k = 0; k < 64; k++) { acc += hist[k]; if (acc >= 0.9 * n) { p90 = (k + 1) / 64; break; } }
    ok([hi / n, lo / n, wash / n, sum / n, p90]); }; im.src = u; });
  let dimRun = 0, dimT = 0;
  for (let t = 0.5; t < QC.end - 0.5; t += 0.75) { if (dip(t)) { dimRun = 0; continue; } const [hi, lo, wash, mean, p90] = await lum(window.renderAt(t));
    // too dark to read: mean luma under 0.05 with 90% of the frame under 0.08 (no sky, no rim light, nothing to read) for
    // 1.5 s or more. 002's stair, Dec 15: 2 s at 0.03 on the PC. A figure against a night sky (mean 0.05, p90 0.09) passes.
    if (mean < 0.05 && p90 < 0.08) { if (!dimRun) dimT = t; dimRun++; if (dimRun === 3) out.push(`${dimT.toFixed(1)}s too dark to read: mean luma ${mean.toFixed(3)}, 90% under ${p90.toFixed(3)}, for 1.5 s or more`); } else dimRun = 0;
    if (hi > 0.25 || wash > 0.6) out.push(`${t.toFixed(1)}s white-out: ${Math.round(hi * 100)}% of the frame near white, ${Math.round(wash * 100)}% washed`);
    if (lo > 0.9) out.push(`${t.toFixed(1)}s black-out: ${Math.round(lo * 100)}% of the frame near black`); }
  return out; });
// Q11 lens: the camera's own clearance, and nothing of the set standing between the camera and him
// (scenes expose QC.frame(t) to set the shot without rendering, and QC.THREE; else renderAt)
let lens = [];
if (!res.noQC) lens = await pg.evaluate(() => { const QC = window.QC, out = [], T = QC.THREE;
  if (!T) return ['scene exposes no QC.THREE (needed for the lens check)'];
  const set = (t) => (QC.frame ? QC.frame(t) : window.renderAt(t));
  const heroSet = new Set(); QC.hero.traverse((o) => heroSet.add(o));
  let hips, head; QC.hero.traverse((o) => { if (o.isBone && !hips && /Hips$/.test(o.name)) hips = o; if (o.isBone && !head && /Head$/.test(o.name)) head = o; });
  const solids = []; QC.scene.traverse((o) => { if (!o.isMesh || heroSet.has(o) || o.isPoints || o.isSprite) return; const m = Array.isArray(o.material) ? o.material[0] : o.material;
    if (!m || m.transparent || m.opacity < 0.9 || !o.geometry || !o.geometry.attributes || !o.geometry.attributes.position) return;
    if (o.isInstancedMesh) o.computeBoundingBox(); else if (!o.geometry.boundingBox) o.geometry.computeBoundingBox(); solids.push(o); });
  const sides = solids.map((o) => { const m = Array.isArray(o.material) ? o.material[0] : o.material; const sd = m.side; m.side = T.DoubleSide; return [m, sd]; });
  const box = new T.Box3(), rc = new T.Raycaster(), ndc = new T.Vector2(), V = () => new T.Vector3();
  const wbox = (o) => box.copy(o.isInstancedMesh ? o.boundingBox : o.geometry.boundingBox).applyMatrix4(o.matrixWorld);
  const aims = (t) => QC.shots.some((s) => s.aims && t >= s.t0 && t < s.t1 && !(QC.reveals && QC.reveals[s.name]));
  let lastNear = -9, run = 0, runT = 0, lastOcc = -9;
  for (let t = 0.25; t < QC.end - 0.25; t += 0.25) { set(t); const cam = QC.cam(); cam.updateMatrixWorld(true); QC.scene.updateMatrixWorld(true); const cp = cam.position;
    // 1. pressed against the set: of 35 rays through the frame, 40% or more meet a surface within 0.4 m
    const close = solids.filter((o) => wbox(o).expandByScalar(1.05).containsPoint(cp));
    let near = 0, full = 0; if (close.length) for (let i = 0; i < 5; i++) for (let j = 0; j < 7; j++) { ndc.set(-0.9 + 1.8 * i / 4, -0.9 + 1.8 * j / 6); rc.setFromCamera(ndc, cam); rc.near = 0; rc.far = 1.0;
      const h = rc.intersectObjects(close, false); if (h.length) { full++; if (h[0].distance < 0.4) near++; } }
    if (near / 35 >= 0.4 && t - lastNear > 0.9) { out.push(`${t.toFixed(2)}s camera against the set: ${Math.round(100 * near / 35)}% of the frame within 0.4 m`); lastNear = t; }
    // 3. a frame filled by one near surface (a door leaf, a wall a metre off): 80% or more of the rays within 1.0 m
    else if (full / 35 >= 0.8 && t - lastNear > 0.9) { out.push(`${t.toFixed(2)}s the set fills the frame: ${Math.round(100 * full / 35)}% of it within 1.0 m`); lastNear = t; }
    // 2. blocked: in a shot that aims at him, both his head and his hips hidden behind solid set (a wall, a door) for 0.5 s or more
    if (aims(t)) { const blocked = [head, hips].every((bn) => { const bp = bn.getWorldPosition(V()), d = bp.distanceTo(cp) - 0.25; if (d <= 0) return false;
        rc.set(cp, bp.clone().sub(cp).normalize()); rc.near = 0.05; rc.far = d;
        const cand = solids.filter((o) => { const bx = wbox(o); return bx.containsPoint(cp) || rc.ray.intersectsBox(bx) && rc.ray.distanceToPoint(bx.getCenter(V())) < d + bx.getSize(V()).length(); });
        return rc.intersectObjects(cand, false).length > 0; });
      if (blocked) { if (!run) runT = t; run++; } else run = 0;
      if (run === 2 && runT - lastOcc > 1) { out.push(`${runT.toFixed(2)}s the set hides him from the camera (head and hips) for 0.5 s or more`); lastOcc = runT; } }
    else run = 0; }
  for (const [m, sd] of sides) m.side = sd;
  return out; });
// Q12 through: the body never passes through a real surface. Between consecutive frames, his hips, chest and head move along a
// short segment; that segment may not cross any mesh of the set, glass included (a transparent pane is still a wall), unless
// the scene names it in QC.passable (curtains of rain, light shafts) or it moves with him. This tests the geometry itself,
// not the scene's own idea of where its openings are (002, Dec 15: Q5 passed while he walked through a pane of glass that
// filled the doorway the scene thought was open).
let through = [];
if (!res.noQC) through = await pg.evaluate(() => { const QC = window.QC, T = QC.THREE, out = [];
  if (!T || !QC.scene) return ['scene exposes no QC.THREE/QC.scene (needed for the pass-through check)'];
  const heroSet = new Set(); QC.hero.traverse((o) => heroSet.add(o));
  const pass = (o) => (QC.passable ? QC.passable(o) : false);
  const footBones = []; QC.hero.traverse((o) => { if (o.isBone && /(LeftToeBase|RightToeBase)$/.test(o.name) && footBones.length < 2) footBones.push(o); });
  const bones = []; QC.hero.traverse((o) => { if (o.isBone && /(Hips|Spine2|Head)$/.test(o.name) && !bones.some((b) => b.name.slice(-5) === o.name.slice(-5))) bones.push(o); });
  const meshes = []; QC.scene.traverse((o) => { if (!o.isMesh || heroSet.has(o) || o.isPoints || o.isSprite || o.isLine) return;
    if (!o.geometry || !o.geometry.attributes || !o.geometry.attributes.position) return; meshes.push(o); });
  const mats = new Map(); for (const o of meshes) for (const m of [].concat(o.material)) if (m && !mats.has(m)) { mats.set(m, m.side); m.side = T.DoubleSide; }
  for (const o of meshes) { if (o.isInstancedMesh) o.computeBoundingBox(); else if (!o.geometry.boundingBox) o.geometry.computeBoundingBox(); }
  const box = new T.Box3(), rc = new T.Raycaster(), V = () => new T.Vector3();
  const wbox = (o) => box.copy(o.isInstancedMesh ? o.boundingBox : o.geometry.boundingBox).applyMatrix4(o.matrixWorld);
  const shown = (o) => { for (let q = o; q; q = q.parent) if (!q.visible) return false; return true; };
  const cutAt = (a, b) => QC.shots.some((s) => s.cut && s.t0 > a && s.t0 <= b);
  let prev = null, prevT = 0; const seen = new Map();
  for (let t = QC.start ?? 0; t < QC.end; t += 1 / 12) { if (QC.world) QC.world(t); QC.pose(t); QC.scene.updateMatrixWorld(true);
    const now = bones.map((b) => b.getWorldPosition(V()));
    if (prev && !(QC.teleportOK && QC.teleportOK(prevT, t))) now.forEach((p, i) => { const a = prev[i], d = p.distanceTo(a); if (d < 1e-4 || d > 1.5) return;
      const dir = p.clone().sub(a).normalize(); rc.set(a, dir); rc.near = 0; rc.far = d;
      const cand = meshes.filter((o) => shown(o) && !pass(o) && rc.ray.intersectsBox(wbox(o).expandByScalar(0.01)));
      const hit = cand.length ? rc.intersectObjects(cand, false)[0] : null;
      if (hit) { const nm = hit.object.name || hit.object.geometry.type; const k = nm + ':' + Math.round(t); if (!seen.has(k)) { seen.set(k, 1); out.push(`${t.toFixed(2)}s ${bones[i].name.replace(/^mixamorig:?/, '')} through ${nm}`); } } });
    // and he never stands on air: one foot or the other has a surface under it within 15 cm (002, Dec 15: a stairwell cut
    // through the floor has to be walked around, not over). Either foot, not "the lower one": on a stair the lower foot is
    // the one leaving the tread below while the upper one stands (Dec 16). A foot pushed into a solid is Q7's to catch.
    const gap = (f) => { rc.set(f.clone().add(V().set(0, 0.05, 0)), V().set(0, -1, 0)); rc.near = 0; rc.far = 0.2;
      const cand = meshes.filter((o) => shown(o) && !pass(o) && rc.ray.intersectsBox(wbox(o).expandByScalar(0.01)));
      return cand.length && rc.intersectObjects(cand, false).length > 0; };
    if (footBones.length && !(QC.airOK && QC.airOK(t)) && !footBones.some((b) => gap(b.getWorldPosition(V())))) {
      const k = 'air:' + Math.round(t * 2); if (!seen.has(k)) { seen.set(k, 1); out.push(`${t.toFixed(2)}s standing on air (no surface under either foot)`); } }
    prev = now; prevT = t; }
  for (const [m, sd] of mats) m.side = sd;
  return out; });
// Q13 himself: his forearms and hands never go through his own chest, and the camera never goes through him (002, Dec 23:
// Gemini saw both in a render that had passed Q1 to Q12). Chest = the line from Spine to Spine2, 7 cm thick, 12 times a second.
let self = [];
if (!res.noQC) self = await pg.evaluate(() => { const QC = window.QC, out = [], Vec3 = QC.hero.position.constructor, B = {};
  QC.hero.traverse((o) => { if (o.isBone) B[o.name.replace(/^mixamorig:?/, '')] ||= o; });
  const at = (n) => B[n].getWorldPosition(new Vec3());
  if (!['Spine', 'Spine2', 'Hips', 'Head', 'LeftForeArm', 'LeftHand', 'RightForeArm', 'RightHand'].every((n) => B[n])) return [];
  const toSeg = (p, a, c) => { const ac = c.clone().sub(a), k = Math.max(0, Math.min(1, p.clone().sub(a).dot(ac) / ac.lengthSq())); return p.distanceTo(a.clone().add(ac.multiplyScalar(k))); };
  let lastArm = -9, lastCam = -9;
  for (let t = QC.start; t < QC.end; t += 1 / 12) { if (QC.frame) QC.frame(t); else QC.pose(t); QC.hero.updateMatrixWorld(true); const a = at('Spine'), c = at('Spine2');
    for (const s of ['Left', 'Right']) { const e = at(s + 'ForeArm'), h = at(s + 'Hand'); let m = 9; for (let k = 0; k <= 8; k++) m = Math.min(m, toSeg(e.clone().lerp(h, k / 8), a, c));
      if (m < 0.07) { if (t - lastArm > 1) out.push(`${t.toFixed(2)}s his ${s.toLowerCase()} arm goes through his own chest`); lastArm = t; } }
    if (QC.frame) { const cp = QC.cam().position, d = Math.min(toSeg(cp, at('Hips'), c), cp.distanceTo(at('Head')));
      if (d < 0.3) { if (t - lastCam > 1) out.push(`${t.toFixed(2)}s the camera goes through him (${d.toFixed(2)} m)`); lastCam = t; } } }
  return out; });
await b.close();
const checks = res.noQC ? { Q1: ['scene exposes no window.QC'] } : {
  Q1: errors,
  Q2: res.height >= 1.6 && res.height <= 2.0 ? [] : [`hero ${res.height} m tall`],
  Q3: res.footing.slice(0, 20),
  Q4: res.snaps.slice(0, 20),
  Q5: res.solids.slice(0, 20),
  Q6: framing,
  Q7: res.bodies.length > 20 ? [...res.bodies.slice(0, 20), `... and ${res.bodies.length - 20} more`] : res.bodies,
  Q8: res.contacts.slice(0, 20),
  Q9: res.doors.slice(0, 20),
  Q10: exposure.slice(0, 20),
  Q11: lens.slice(0, 20),
  Q12: through.slice(0, 30),
  Q13: self.slice(0, 20),
};
const pass = Object.values(checks).every((v) => v.length === 0);
// Q7 detail for fixing: each solid he enters, with the time spans
const q7spans = {}; for (const h of res.bodies || []) { const m = h.match(/^([\d.]+)s \S+ inside (.+)$/); if (!m) continue; const k = m[2].replace(/ \d+$/, ''), t = +m[1];
  const a = (q7spans[k] ||= []); if (a.length && t - a[a.length - 1][1] < 0.5) a[a.length - 1][1] = t; else a.push([t, t]); }
const report = { scene, sha256: sha, pass, q7spans, when: new Date().toISOString(), height: res.height, maxSnapM: res.maxSnap && +res.maxSnap.toFixed(3), checks };
mkdirSync('qc', { recursive: true }); writeFileSync(`qc/${basename(scene, '.html')}.qc.json`, JSON.stringify(report, null, 2) + '\n');
for (const [k, v] of Object.entries(checks)) console.log(`${k} ${v.length ? 'FAIL' : 'ok'}${v.length ? '\n  ' + v.join('\n  ') : ''}`);
console.log(pass ? 'PASS' : 'FAIL', `qc/${basename(scene, '.html')}.qc.json`);
process.exit(pass ? 0 : 1);
