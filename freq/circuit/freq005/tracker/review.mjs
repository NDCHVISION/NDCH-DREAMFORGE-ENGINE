// render one small frame per step for a by-eye review of the whole film
import { writeFileSync, mkdirSync } from 'node:fs';
const { chromium } = await import('/opt/npm-tools/node_modules/playwright/index.mjs');
const [,, out, a, z, st, w, h] = process.argv; mkdirSync(out, { recursive: true });
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage(); p.on('pageerror', (e) => console.log('ERR', e.message));
await p.goto(`http://127.0.0.1:8772/machu.html?w=${w}&h=${h}&bpm=123.16`); await p.waitForFunction(() => window.READY, null, { timeout: 240000 });
for (let t = +a, i = 0; t < +z; t += +st, i++) { const d = await p.evaluate((t) => window.renderAt(t), t); writeFileSync(`${out}/r_${String(i).padStart(4, '0')}.jpg`, Buffer.from(d.split(',')[1], 'base64')); }
await b.close();
