import { chromium } from '/opt/npm-tools/node_modules/playwright/index.mjs';
import { writeFileSync, copyFileSync, mkdirSync, existsSync } from 'node:fs';
import { basename } from 'node:path';
// node bind.mjs <outDir> <base.fbx> <anim.fbx>... ; output <outDir>/<character>_<move>.glb
const [,, outDir, baseFbx, ...anims] = process.argv; mkdirSync(outDir, { recursive: true }); const IN = new URL('./in', import.meta.url).pathname; mkdirSync(IN, { recursive: true });
copyFileSync(baseFbx, `${IN}/base_${basename(baseFbx)}`);
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'] });
const pg = await b.newPage(); pg.on('pageerror', e => console.log('ERR', e.message));
await pg.goto('http://127.0.0.1:8765/convert.html'); await pg.waitForFunction(() => window.READY);
for (const f of anims) {
  const m = basename(f).match(/^anim_([a-z]+)_(.+?)(?: \(\d+\))?\.fbx$/); if (!m) { console.log('skip', f); continue; }
  const [, cn, move] = m; const out = `${outDir}/${cn}_${move}.glb`; if (existsSync(out)) continue;
  copyFileSync(f, `${IN}/${basename(f)}`);
  const r = await pg.evaluate(([bu, au, c]) => window.convertBind(bu, au, c), [`/in/base_${basename(baseFbx)}`, `/in/${encodeURIComponent(basename(f))}`, move]);
  writeFileSync(out, Buffer.from(r.b64, 'base64')); console.log(cn, move, r.tracks + ' tracks', r.duration + 's', Math.round(r.b64.length * 0.75 / 1e6) + 'MB');
}
await b.close();
