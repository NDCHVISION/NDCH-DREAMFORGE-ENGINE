// render one still per query string: node view.mjs out.jpg w h t 'q1' 'q2' ... -> tiles them horizontally
import { writeFileSync, mkdirSync } from 'node:fs';
import { execSync } from 'node:child_process';
const { chromium } = await import('/opt/npm-tools/node_modules/playwright/index.mjs');
const [,, out, w, h, t, ...qs] = process.argv;
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const files = [];
for (const [i, q] of qs.entries()) {
  const p = await b.newPage(); p.on('pageerror', (e) => console.log('ERR', e.message)); p.on('console', (m) => { if (m.type() === 'error') console.log('CERR', m.text()); });
  await p.goto(`http://127.0.0.1:8772/machu.html?w=${w}&h=${h}&bpm=119&${q}`); await p.waitForFunction(() => window.READY, null, { timeout: 240000 });
  const tq = (q.match(/(?:^|&)t=([\d.]+)/) || [])[1]; const d = await p.evaluate((tt) => window.renderAt(tt), +(tq ?? t)); const f = `/tmp/mv_${i}.jpg`; writeFileSync(f, Buffer.from(d.split(',')[1], 'base64')); files.push(f); await p.close(); }
await b.close();
execSync(`ffmpeg -v error -y ${files.map((f) => `-i ${f}`).join(' ')} -filter_complex "${files.map((_, i) => `[${i}]`).join('')}hstack=${files.length}" ${out}`);
