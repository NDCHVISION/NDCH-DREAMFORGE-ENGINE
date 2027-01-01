// The older render reposted as 002 II (docs/NUMBERING.md): covers.mjs with the numeral on the number line.
// REALMS 002 · SOVEREIGN (photoreal): covers in the REALMS template (assets/covers/README.md, "REALMS covers"), horizontal
// 1920x1080 and vertical 1080x1920. Backgrounds are frames of the 002 photoreal video itself: the vertical from the PC
// render at 0:18 (the moon over the headland, its glitter path on the sea); the horizontal is the outro's wide (5:05),
// the tower turning its beams over the headland, drawn at 16:9 by the scene below (at 0:18 the moon sits under the title).
//   node realms/tracks/002_SOVEREIGN/mv/run/covers.mjs        (from the repository root; serves freq/circuit on :8767)
import { readFileSync, writeFileSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import http from 'node:http';
const { chromium } = await import(process.env.PLAYWRIGHT || 'playwright');
const ROOT = join(dirname(fileURLToPath(import.meta.url)), '../../../../..');
const b64 = (p) => readFileSync(join(ROOT, p)).toString('base64');
const FONT_R = b64('assets/fonts/CormorantGaramond-Regular.ttf'), FONT_B = b64('assets/fonts/CormorantGaramond-Bold.ttf');
const LOGO = b64('assets/brand/ndch_emblem_gold_rgba.png');
const browser = await chromium.launch({ executablePath: process.env.CHROME || undefined, args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });

// the horizontal background: the scene itself at 1920x1080
const bgH = join(ROOT, 'realms/tracks/002_SOVEREIGN/mv/cover/bg_horizontal_t305.jpg');
try { readFileSync(bgH); } catch {
  const types = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.png': 'image/png', '.glb': 'model/gltf-binary' };
  const srv = http.createServer((q, r) => { const f = join(ROOT, 'freq/circuit', decodeURIComponent(q.url.split('?')[0]));
    try { const d = readFileSync(f); r.writeHead(200, { 'content-type': types[f.slice(f.lastIndexOf('.'))] || 'application/octet-stream' }); r.end(d); } catch { r.writeHead(404); r.end(); } }).listen(8767);
  const pg = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
  await pg.goto('http://127.0.0.1:8767/realms_002.html?w=1920&h=1080');
  await pg.waitForFunction(() => window.READY === true, null, { timeout: 600000 });
  const u = await pg.evaluate(() => window.renderAt(305));
  writeFileSync(bgH, Buffer.from(u.split(',')[1], 'base64')); await pg.close(); srv.close();
}

const page = (w, h, bg, v) => `<!doctype html><html><head><style>
@font-face { font-family: CG; src: url(data:font/ttf;base64,${FONT_R}); font-weight: 400; }
@font-face { font-family: CG; src: url(data:font/ttf;base64,${FONT_B}); font-weight: 700; }
html,body { margin:0; width:${w}px; height:${h}px; overflow:hidden; background:#000; }
.bg { position:absolute; inset:0; background:url(data:image/jpeg;base64,${bg}) center/cover; }
.shade { position:absolute; inset:0; background: radial-gradient(ellipse ${v ? '80% 34%' : '60% 48%'} at 50% ${v ? '34%' : '42%'}, rgba(0,0,0,.42), rgba(0,0,0,0) 70%); }
.box { position:absolute; left:0; right:0; top:${v ? 12.5 : 7}%; text-align:center; font-family:CG; color:#f4efe6; text-shadow: 0 2px 18px rgba(0,0,0,.75), 0 0 2px rgba(0,0,0,.6); }
.logo { width:${v ? 150 : 128}px; filter: drop-shadow(0 4px 14px rgba(0,0,0,.6)); }
.series { margin-top:${v ? 16 : 10}px; font-size:${v ? 40 : 32}px; letter-spacing:.42em; color:#d7b56d; font-weight:700; padding-left:.42em; }
.title { margin-top:${v ? 8 : 2}px; font-size:${v ? 150 : 128}px; font-weight:700; line-height:.98; letter-spacing:.03em; }
.rule { width:${v ? 300 : 360}px; height:2px; margin:${v ? 26 : 18}px auto ${v ? 18 : 12}px; background: linear-gradient(90deg, rgba(215,181,109,0), #d7b56d, rgba(215,181,109,0)); }
.realm { font-size:${v ? 38 : 32}px; letter-spacing:.55em; padding-left:.55em; color:#e9e2d3; }
.bin { margin-top:${v ? 18 : 12}px; font-size:${v ? 27 : 24}px; color:#d7b56d; font-weight:700; line-height:1.45; letter-spacing:.02em; }
</style></head><body><div class="bg"></div><div class="shade"></div><div class="box">
<img class="logo" src="data:image/png;base64,${LOGO}"><div class="series">NDCH REALMS · 002 II</div>
<div class="title">${v ? 'I AM<br>SOVEREIGN' : 'I AM SOVEREIGN'}</div><div class="rule"></div><div class="realm">SOVEREIGN</div>
<div class="bin">Binaural: Core Reboot · L 246.942 Hz / R 254.772 Hz<br>7.83 Hz beat (theta) · 🎧 best with headphones</div></div></body></html>`;

for (const [name, w, h, bgFile, v] of [['vertical', 1080, 1920, 'bg_vertical_t18.jpg', true], ['horizontal', 1920, 1080, 'bg_horizontal_t305.jpg', false]]) {
  const pg = await browser.newPage({ viewport: { width: w, height: h } });
  await pg.setContent(page(w, h, b64(`realms/tracks/002_SOVEREIGN/mv/cover/${bgFile}`), v)); await pg.waitForTimeout(400);
  const out = join(ROOT, `assets/covers/REALMS_002_II_SOVEREIGN_photoreal_${name}.jpg`);
  await pg.screenshot({ path: out, type: 'jpeg', quality: 92 }); console.log('wrote', out); await pg.close();
}
await browser.close();
