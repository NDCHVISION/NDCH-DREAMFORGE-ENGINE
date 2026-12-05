import { chromium } from '/opt/npm-tools/node_modules/playwright/index.mjs';
import { writeFileSync, copyFileSync, mkdirSync } from 'node:fs';
import { basename } from 'node:path';
const [,, outDir, ...files] = process.argv; mkdirSync(outDir, { recursive: true }); mkdirSync(new URL('./in', import.meta.url).pathname, { recursive: true });
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'] });
const pg = await b.newPage(); pg.on('pageerror', e => console.log('ERR', e.message));
await pg.goto('http://127.0.0.1:8765/convert.html'); await pg.waitForFunction(() => window.READY);
for (const f of files) {
  const name = basename(f).replace(/\.fbx$/i, '').replace(/ \(\d+\)$/, ''); copyFileSync(f, new URL(`./in/${name}.fbx`, import.meta.url).pathname);
  const clip = name.replace(/^ndch_[a-z]+_/, '');
  const r = await pg.evaluate(([u, c]) => window.convert(u, c), [`/in/${name}.fbx`, clip]);
  writeFileSync(`${outDir}/${name}.glb`, Buffer.from(r.b64, 'base64'));
  console.log(name, 'skinned meshes', r.meshes, 'bones', r.bones, r.clips.join(','), Math.round(r.b64.length * 0.75 / 1e6) + 'MB');
}
await b.close();
