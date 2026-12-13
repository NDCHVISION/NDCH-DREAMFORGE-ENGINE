const { chromium } = await import('/opt/npm-tools/node_modules/playwright/index.mjs');
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage(); p.on('pageerror', (e) => console.log('ERR', e.message));
await p.goto('http://127.0.0.1:8772/machu.html?w=64&h=114&bpm=123.16'); await p.waitForFunction(() => window.READY, null, { timeout: 240000 });
const [a, z, st] = process.argv.slice(2).map(Number);
const r = await p.evaluate(([a, z, st]) => { const out = [];
  const info = ['P_HUAYNA', 'P_RIVER', 'P_INTI'].map((n) => n); 
  const feet = []; QC.hero.traverse((o) => { if (o.isBone && /(Left|Right)(Foot|ToeBase)$/.test(o.name)) feet.push(o); });
  for (let t = a; t < z; t += st) { const h = window.BODYHITS(t); QC.hero.updateMatrixWorld(true);
    let fm = 1e9; for (const f of feet) { const q = f.getWorldPosition(QC.hero.position.clone()); fm = Math.min(fm, q.y - QC.ground(q.x, q.z, q.y) + 0.1); }
    if (h.length || fm < -0.05 || fm > 0.3) out.push(t.toFixed(2) + ' foot ' + fm.toFixed(2) + ' ' + [...new Set(h)].join(',')); }
  return out; }, [a, z, st]);
console.log(r.length + ' bad samples'); console.log(r.slice(0, 60).join('\n'));
await b.close();
