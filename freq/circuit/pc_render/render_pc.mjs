// REALMS photoreal: full render on this PC's graphics card, then encode with the song.
// Run by RUN_RENDER.bat as `node render_pc.mjs <job>` (001, 003). Safe to stop and start again: frames already on disk are skipped.
import http from 'node:http';
import { readFileSync, writeFileSync, existsSync, mkdirSync, statSync, rmSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { spawnSync } from 'node:child_process';
import { join, extname, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { chromium } from 'playwright';
const HERE = dirname(fileURLToPath(import.meta.url));
const REL = join(HERE, '..', 'REALMS_RELEASES');
const JOBS = {
  '001': { scene: 'realms_001.html', frames: 'frames', out: join(REL, '001_ABUNDANCE'),
    audio: 'REALMS_001_ABUNDANCE_DreamForge_L293.7-R302.7Hz_9Hz-alpha_binaural_youtube.mp4', audioCopy: true,
    final: 'REALMS_001_ABUNDANCE_photoreal_DreamForge_L293.7-R302.7Hz_9Hz-alpha_binaural_vertical.mp4' },
  '003': { scene: 'realms_003.html', frames: 'frames_003', out: join(REL, '003_INFINITE_MIND'),
    audio: 'REALMS_003_INFINITE_MIND_LucidCommander_L340-R354.5Hz_14.5Hz-beta_binaural.wav', audioCopy: false,
    final: 'REALMS_003_INFINITE_MIND_photoreal_LucidCommander_L340-R354.5Hz_14.5Hz-beta_binaural_vertical.mp4' },
};
const JOB = JOBS[process.argv[2] || '001']; if (!JOB) { console.error('unknown job', process.argv[2]); process.exit(2); }
const W = 1080, H = 1920, FPS = 24, PORT = 8766, SS = +(process.env.SS || 2);
const FINAL = join(JOB.out, JOB.final), AUDIO = join(JOB.out, JOB.audio);
if (existsSync(FINAL) && statSync(FINAL).size > 1e6) { console.log('already finished:', FINAL); process.exit(0); }
const FRAMES = join(HERE, JOB.frames); mkdirSync(FRAMES, { recursive: true });
// the hub's pre-render gate: only a scene that passed qc_circuit.mjs as it is now renders full size
const qcFile = join(HERE, 'qc', JOB.scene.replace('.html', '.qc.json'));
const qc = existsSync(qcFile) ? JSON.parse(readFileSync(qcFile, 'utf8')) : { pass: false };
const sha = createHash('sha256').update(readFileSync(join(HERE, JOB.scene))).digest('hex');
if (!qc.pass || qc.sha256 !== sha) { console.error(`REFUSED: ${JOB.scene} has no passing quality check for its current contents.`); process.exit(3); }
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.json': 'application/json', '.png': 'image/png', '.glb': 'model/gltf-binary' };
const srv = http.createServer((req, res) => { const p = join(HERE, decodeURIComponent(req.url.split('?')[0]));
  if (!p.startsWith(HERE) || !existsSync(p) || statSync(p).isDirectory()) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'Content-Type': TYPES[extname(p)] || 'application/octet-stream' }); res.end(readFileSync(p)); }).listen(PORT);
const LARGS = { args: ['--ignore-gpu-blocklist', '--enable-gpu', '--use-angle=d3d11', '--enable-gpu-rasterization'] };
// the PC's own Google Chrome first (no download); Playwright's bundled Chromium only if Chrome is missing
const b = await chromium.launch({ ...LARGS, channel: 'chrome' }).catch(() => chromium.launch({ ...LARGS, channel: 'msedge' })).catch(() => chromium.launch(LARGS));
const pg = await b.newPage({ viewport: { width: W, height: H } });
pg.on('pageerror', (e) => console.log('ERR', e.message));
await pg.goto(`http://127.0.0.1:${PORT}/${JOB.scene}?w=${W}&h=${H}&ss=${SS}`);   // ss=2: drawn at 2160x3840 and scaled down
await pg.waitForFunction(() => window.READY === true, null, { timeout: 600000 });
const gl = await pg.evaluate(() => { const c = document.createElement('canvas').getContext('webgl2'); const e = c && c.getExtension('WEBGL_debug_renderer_info'); return e ? c.getParameter(e.UNMASKED_RENDERER_WEBGL) : 'unknown'; });
console.log(`REALMS ${process.argv[2] || '001'}  graphics:`, gl); if (/swiftshader|llvmpipe|basic render/i.test(gl)) console.log('NOTE: software rendering (no GPU). It will work, just slowly.');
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
const audioArgs = JOB.audioCopy ? ['-c:a', 'copy'] : ['-c:a', 'aac', '-b:a', '320k', '-ar', '48000'];
const ff = spawnSync('ffmpeg', ['-y', '-framerate', String(FPS), '-start_number', String(f0), '-i', join(FRAMES, 'f_%05d.jpg'), '-i', AUDIO,
  '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'libx264', '-preset', 'slow', '-crf', '14', '-profile:v', 'high', '-pix_fmt', 'yuv420p',
  '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', ...audioArgs, '-shortest', '-movflags', '+faststart', FINAL], { stdio: 'inherit' });
if (ff.status !== 0) { console.error('ffmpeg failed'); process.exit(6); }
console.log('DONE:', FINAL);
rmSync(FRAMES, { recursive: true, force: true }); console.log('frames removed to free disk space');   // the video is the keeper; frames run to several GB
