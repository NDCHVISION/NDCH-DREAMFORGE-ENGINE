// camera continuity: inside a shot the lens must not jump (an occlusion pull-in that snaps, a reframe that pops)
const { chromium } = await import('/opt/npm-tools/node_modules/playwright/index.mjs');
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage(); p.on('pageerror', (e) => console.log('ERR', e.message));
await p.goto('http://127.0.0.1:8772/machu.html?w=64&h=114&bpm=123.16'); await p.waitForFunction(() => window.READY, null, { timeout: 240000 });
const r = await p.evaluate(() => { const out = []; const cuts = QC.shots.map((s) => s.t0); let prev = null, pt = 0, prevH = null;
  for (let f = 0; f < QC.end * 24; f++) { const t = f / 24; QC.pose(t); const c = QC.cam().position.clone(), h = QC.hero.position.clone();
    out.push([t, prev && !cuts.some((x) => x > pt && x <= t) ? c.distanceTo(prev) : -1]); prev = c; prevH = h; pt = t; }
  return out; });
const bad = []; for (let i = 2; i < r.length - 2; i++) { const d = r[i][1]; if (d < 0) continue; const nb = [r[i - 2][1], r[i - 1][1], r[i + 1][1], r[i + 2][1]].filter((x) => x >= 0); const ref = Math.max(0.02, ...nb.map((x) => x).sort((a, b) => a - b).slice(0, 2));
  if (d > 0.2 && d > 3 * ref) bad.push(r[i][0].toFixed(2) + ' jump ' + d.toFixed(2) + ' m (neighbours ~' + ref.toFixed(2) + ')'); }
console.log(bad.length + ' camera pops'); console.log(bad.slice(0, 50).join('\n'));
await b.close();
