import { chromium } from '/opt/npm-tools/node_modules/playwright/index.mjs';
import { writeFileSync, mkdirSync, existsSync } from 'node:fs';
// node render.mjs <outDir> <w> <h> <fps> <from> <to|end> [step]
// env: PAGE=page.html[?params]  OFFSET=s (page time = frame time - OFFSET; frames are named by frame time)
//      TMAP="a0:b0,a1:b1,..." piecewise-linear frame time -> page time (overrides OFFSET)
//      SKIP=1 skip frames that already exist (resume)
const [,, out, w, h, fps, from, to, step] = process.argv;
mkdirSync(out, { recursive: true });
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'] });
const pg = await b.newPage({ viewport: { width: +w, height: +h } });
pg.on('console', m => { const s = m.text(); if (!/GPU stall|GL Driver/.test(s)) console.log('page:', s); }); pg.on('pageerror', e => console.log('ERR', e.message));
const page = process.env.PAGE || 'index.html';
await pg.goto(`http://127.0.0.1:8765/${page}${page.includes('?') ? '&' : '?'}w=${w}&h=${h}`);
await pg.waitForFunction(() => window.READY === true, null, { timeout: 180000 });
const meta = await pg.evaluate(() => window.META); console.log(JSON.stringify(meta));
const OFF = +(process.env.OFFSET || 0);
const TM = process.env.TMAP ? process.env.TMAP.split(',').map((p) => p.split(':').map(Number)) : null;
const map = (t) => { if (!TM) return t - OFF; let i = 0; while (i < TM.length - 2 && t > TM[i + 1][0]) i++; const [a0, b0] = TM[i], [a1, b1] = TM[i + 1]; return b0 + (t - a0) * (b1 - b0) / (a1 - a0); };
const F = +fps, t0 = +from, t1 = to === 'end' ? meta.END + OFF : +to, st = +(step || 1);
const start = Date.now(); let n = 0;
for (let f = Math.round(t0 * F); f < Math.round(t1 * F); f += st) {
  const file = `${out}/f_${String(f).padStart(5, '0')}.jpg`;
  if (process.env.SKIP && existsSync(file)) continue;
  const url = await pg.evaluate((t) => window.renderAt(t), map(f / F));
  writeFileSync(file, Buffer.from(url.split(',')[1], 'base64')); n++;
}
console.log('frames', n, 'sec/frame', ((Date.now() - start) / 1000 / Math.max(n, 1)).toFixed(2));
await b.close();
