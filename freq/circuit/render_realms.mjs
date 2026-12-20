// REALMS render driver for THE CIRCUIT scenes (e.g. realms_002B.html).
// Usage:
//   node render_realms.mjs <scene.html> stills <outDir> <w> <h>
//   node render_realms.mjs <scene.html> frames <outDir> <w> <h> <fps> <from|start> <to|end> [step]
// Plates (any side >= 1080 px) are refused unless qc/<scene>.qc.json passed for the scene's current SHA-256 (qc_circuit.mjs).
// Env: PW_MODULE (playwright index.mjs; default /opt/npm-tools copy if present), CHROME (default /usr/bin/google-chrome if present,
//      else Playwright's own Chromium), PORT (default 8765). Serve this folder first: python3 -m http.server 8765
import { writeFileSync, mkdirSync, existsSync } from 'node:fs';
const NPM_TOOLS = '/opt/npm-tools/node_modules/playwright/index.mjs';
const PW = process.env.PW_MODULE || (existsSync(NPM_TOOLS) ? NPM_TOOLS : 'playwright');
const { chromium } = await import(PW);
const [,, scene, mode, out, w, h, fps, from, to, step] = process.argv;
if (!scene || !['stills', 'frames'].includes(mode)) { console.error('see usage at top of file'); process.exit(2); }
// Hard gate (CIRCUIT_QUALITY.md): plates (any side >= 1080 px) render only from a scene that passed qc_circuit.mjs as it is now.
if (mode === 'frames' && Math.max(+w, +h) >= 1080) {
  const { readFileSync: rf, existsSync: ex } = await import('node:fs'); const { createHash } = await import('node:crypto');
  const rep = `qc/${scene.replace(/^.*\//, '').replace(/\.html$/, '')}.qc.json`;
  const sha = createHash('sha256').update(rf(scene)).digest('hex');
  const r = ex(rep) ? JSON.parse(rf(rep, 'utf8')) : null;
  const NEED = ['Q1', 'Q2', 'Q3', 'Q4', 'Q5', 'Q6', 'Q7', 'Q8', 'Q9', 'Q10', 'Q11', 'Q12'];   // a report from before Q7-Q11 doesn't count
  if (!r || !r.pass || r.sha256 !== sha || NEED.some((k) => !(r.checks && k in r.checks))) {
    console.error(`REFUSED: ${scene} has no passing QC for its current contents (${rep}). Run: node qc_circuit.mjs ${scene}`); process.exit(3); }
}
mkdirSync(out, { recursive: true });
const launch = { args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] };
const CHROME = process.env.CHROME || (existsSync('/usr/bin/google-chrome') ? '/usr/bin/google-chrome' : '');
if (CHROME) launch.executablePath = CHROME;
const b = await chromium.launch(launch);
const pg = await b.newPage({ viewport: { width: +w, height: +h } });
pg.on('console', m => console.log('page:', m.text())); pg.on('pageerror', e => console.log('ERR', e.message));
await pg.goto(`http://127.0.0.1:${process.env.PORT || 8765}/${scene}?w=${w}&h=${h}`);
await pg.waitForFunction(() => window.READY === true, null, { timeout: 180000 });
const meta = await pg.evaluate(() => window.META); console.log(JSON.stringify({ ...meta, STILLS: meta.STILLS }));
const save = (name, url) => writeFileSync(`${out}/${name}.jpg`, Buffer.from(url.split(',')[1], 'base64'));
const start = Date.now(); let n = 0;
if (mode === 'stills') {
  for (const name of (Array.isArray(meta.STILLS) ? meta.STILLS : Object.keys(meta.STILLS || {}))) { save(name, await pg.evaluate((s) => window.renderAt(0, s), name)); n++; }
} else {
  const F = +fps, t0 = from === 'start' ? meta.START : +from, t1 = to === 'end' ? meta.END : +to, st = +(step || 1);
  for (let f = Math.round(t0 * F); f < Math.round(t1 * F); f += st) {
    save(`f_${String(f).padStart(5, '0')}`, await pg.evaluate((t) => window.renderAt(t), f / F)); n++;
  }
}
console.log('images', n, 'sec/image', ((Date.now() - start) / 1000 / Math.max(n, 1)).toFixed(2));
await b.close();
