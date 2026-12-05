import { chromium } from '/opt/npm-tools/node_modules/playwright/index.mjs';
import { writeFileSync, mkdirSync } from 'node:fs';
const [,, out, w, h, fps, from, to, step] = process.argv;
mkdirSync(out, { recursive: true });
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'] });
const pg = await b.newPage({ viewport: { width: +w, height: +h } });
pg.on('console', m => console.log('page:', m.text())); pg.on('pageerror', e => console.log('ERR', e.message));
await pg.goto(`http://127.0.0.1:8765/scene.html?w=${w}&h=${h}`);
await pg.waitForFunction(() => window.READY === true, null, { timeout: 120000 });
const meta = await pg.evaluate(() => window.META); console.log(JSON.stringify(meta));
const F = +fps, t0 = +from, t1 = to === 'end' ? meta.END : +to, st = +(step || 1);
const start = Date.now(); let n = 0;
for (let f = Math.round(t0 * F); f < Math.round(t1 * F); f += st) {
  const url = await pg.evaluate((t) => window.renderAt(t), f / F);
  writeFileSync(`${out}/f_${String(f).padStart(5, '0')}.jpg`, Buffer.from(url.split(',')[1], 'base64')); n++;
}
console.log('frames', n, 'sec/frame', ((Date.now() - start) / 1000 / n).toFixed(2));
await b.close();
