// REALMS 001 photoreal: full render on this PC's graphics card, then encode with the song.
// Run by RUN_RENDER.bat. Safe to stop and start again: frames already on disk are skipped.
import http from 'node:http';
import { readFileSync, writeFileSync, existsSync, mkdirSync, statSync, readdirSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { spawnSync } from 'node:child_process';
import { join, extname, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { chromium } from 'playwright';
const HERE = dirname(fileURLToPath(import.meta.url));
const SCENE = 'realms_001.html', W = 1080, H = 1920, FPS = 24, PORT = 8766;
const FRAMES = join(HERE, 'frames'); mkdirSync(FRAMES, { recursive: true });
const OUT = join(HERE, '..', 'REALMS_RELEASES', '001_ABUNDANCE');
const AUDIO = join(OUT, 'REALMS_001_ABUNDANCE_DreamForge_L293.7-R302.7Hz_9Hz-alpha_binaural_youtube.mp4');
const FINAL = join(OUT, 'REALMS_001_ABUNDANCE_photoreal_DreamForge_L293.7-R302.7Hz_9Hz-alpha_binaural_vertical.mp4');
// the hub's pre-render gate: only a scene that passed qc_circuit.mjs as it is now renders full size
const qc = JSON.parse(readFileSync(join(HERE, 'qc', 'realms_001.qc.json'), 'utf8'));
const sha = createHash('sha256').update(readFileSync(join(HERE, SCENE))).digest('hex');
if (!qc.pass || qc.sha256 !== sha) { console.error('REFUSED: realms_001.html has no passing quality check for its current contents.'); process.exit(3); }
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.json': 'application/json', '.png': 'image/png', '.glb': 'model/gltf-binary' };
const srv = http.createServer((req, res) => { const p = join(HERE, decodeURIComponent(req.url.split('?')[0]));
  if (!p.startsWith(HERE) || !existsSync(p) || statSync(p).isDirectory()) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'Content-Type': TYPES[extname(p)] || 'application/octet-stream' }); res.end(readFileSync(p)); }).listen(PORT);
const b = await chromium.launch({ args: ['--ignore-gpu-blocklist', '--enable-gpu', '--use-angle=d3d11', '--enable-gpu-rasterization'] });
const pg = await b.newPage({ viewport: { width: W, height: H } });
pg.on('pageerror', (e) => console.log('ERR', e.message));
await pg.goto(`http://127.0.0.1:${PORT}/${SCENE}?w=${W}&h=${H}`);
await pg.waitForFunction(() => window.READY === true, null, { timeout: 600000 });
const gl = await pg.evaluate(() => { const c = document.createElement('canvas').getContext('webgl2'); const e = c && c.getExtension('WEBGL_debug_renderer_info'); return e ? c.getParameter(e.UNMASKED_RENDERER_WEBGL) : 'unknown'; });
console.log('graphics:', gl); if (/swiftshader|llvmpipe|basic render/i.test(gl)) console.log('NOTE: software rendering (no GPU). It will work, just slowly.');
const meta = await pg.evaluate(() => window.META);
const f0 = Math.round(meta.START * FPS), f1 = Math.round(meta.END * FPS), total = f1 - f0;
const name = (f) => join(FRAMES, `f_${String(f).padStart(5, '0')}.jpg`);
const LIMIT = +process.env.LIMIT || Infinity;
let done = 0; for (let f = f0; f < f1; f++) if (existsSync(name(f)) && statSync(name(f)).size > 10000) done++;
console.log(`frames: ${total} total, ${done} already rendered`);
const t0 = Date.now(); let n = 0;
for (let f = f0; f < f1 && n < LIMIT; f++) { if (existsSync(name(f)) && statSync(name(f)).size > 10000) continue;
  const url = await pg.evaluate((t) => window.renderAt(t), f / FPS); writeFileSync(name(f), Buffer.from(url.split(',')[1], 'base64')); n++; done++;
  if (n % 48 === 0) { const per = (Date.now() - t0) / 1000 / n, left = (total - done) * per;
    console.log(`${done}/${total} frames (${(100 * done / total).toFixed(1)}%), ${per.toFixed(2)} s/frame, about ${(left / 3600).toFixed(1)} h left`); } }
await b.close(); srv.close();
if (n >= LIMIT) { console.log('LIMIT reached (test run)'); process.exit(0); }
console.log('all frames rendered; encoding');
const missing = []; for (let f = f0; f < f1; f++) if (!existsSync(name(f))) missing.push(f); if (missing.length) { console.error('missing frames:', missing.slice(0, 10)); process.exit(4); }
if (!existsSync(AUDIO)) { console.error('song not found:', AUDIO); process.exit(5); }
const ff = spawnSync('ffmpeg', ['-y', '-framerate', String(FPS), '-start_number', String(f0), '-i', join(FRAMES, 'f_%05d.jpg'), '-i', AUDIO,
  '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-profile:v', 'high', '-pix_fmt', 'yuv420p',
  '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'copy', '-shortest', '-movflags', '+faststart', FINAL], { stdio: 'inherit' });
if (ff.status !== 0) { console.error('ffmpeg failed'); process.exit(6); }
console.log('DONE:', FINAL);
