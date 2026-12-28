// REALMS photoreal: full render on this PC's graphics card, then encode with the song.
// Run by RUN_RENDER.bat as `node render_pc.mjs <job>` (001, 002, 003). Safe to stop and start again: frames already on disk are skipped.
import http from 'node:http';
import { readFileSync, writeFileSync, existsSync, mkdirSync, statSync, rmSync, appendFileSync } from 'node:fs';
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
  '002': { scene: 'realms_002.html', frames: 'frames_002', out: join(REL, '002_SOVEREIGN'),
    audio: 'REALMS_002_SOVEREIGN_CoreReboot_L246.9-R254.8Hz_7.83Hz-theta_binaural.wav', audioCopy: false,
    final: 'REALMS_002_SOVEREIGN_photoreal_CoreReboot_L246.9-R254.8Hz_7.83Hz-theta_binaural_vertical.mp4' },
  '003': { scene: 'realms_003.html', frames: 'frames_003', out: join(REL, '003_INFINITE_MIND'),
    audio: 'REALMS_003_INFINITE_MIND_LucidCommander_L340-R354.5Hz_14.5Hz-beta_binaural.wav', audioCopy: false,
    final: 'REALMS_003_INFINITE_MIND_photoreal_LucidCommander_L340-R354.5Hz_14.5Hz-beta_binaural_vertical.mp4' },
};
const JOB = JOBS[process.argv[2] || '001']; if (!JOB) { console.error('unknown job', process.argv[2]); process.exit(2); }
const W = 1080, H = 1920, FPS = 24, PORT = 8766, SS = +(process.env.SS || 2);
const FINAL = join(JOB.out, JOB.final), AUDIO = join(JOB.out, JOB.audio);
// PATCH="74-76.5,245.5-259": redraw only these stretches (seconds) after a scene fix, each to its own silent clip
// (<final>_patch_<from>-<to>.mp4) for splicing into the finished master. The full video is left alone.
const PATCH = (process.env.PATCH || '').split(',').filter(Boolean).map((r) => r.split('-').map(Number));
if (!PATCH.length && existsSync(FINAL) && statSync(FINAL).size > 1e6) { console.log('already finished:', FINAL); process.exit(0); }
// frames are kept per scene version: after a scene fix the redraw starts clean instead of resuming on frames of the old scene (Dec 22)
const sha = createHash('sha256').update(readFileSync(join(HERE, JOB.scene))).digest('hex');
const FRAMES = join(HERE, `${JOB.frames}_${sha.slice(0, 8)}${PATCH.length ? '_patch' : ''}`); mkdirSync(FRAMES, { recursive: true });
// the hub's pre-render gate: only a scene that passed qc_circuit.mjs as it is now renders full size
const qcFile = join(HERE, 'qc', JOB.scene.replace('.html', '.qc.json'));
const qc = existsSync(qcFile) ? JSON.parse(readFileSync(qcFile, 'utf8')) : { pass: false };
if (!qc.pass || qc.sha256 !== sha) { console.error(`REFUSED: ${JOB.scene} has no passing quality check for its current contents.`); process.exit(3); }
// and the report must come from the current checker: Q7-Q11 (bodies, contacts, doors, exposure, lens) were added after the
// owner caught feet in the treads, a wall and door walked through and a crank wound in mid-air in 002's first render
const NEED = ['Q1', 'Q2', 'Q3', 'Q4', 'Q5', 'Q6', 'Q7', 'Q8', 'Q9', 'Q10', 'Q11', 'Q12'];
const lacks = NEED.filter((k) => !(qc.checks && k in qc.checks));
if (lacks.length) { console.error(`REFUSED: ${JOB.scene} has no passing quality check from the current checker (missing ${lacks.join(', ')}).`); process.exit(3); }
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.json': 'application/json', '.png': 'image/png', '.glb': 'model/gltf-binary' };
const srv = http.createServer((req, res) => { const p = join(HERE, decodeURIComponent(req.url.split('?')[0]));
  if (!p.startsWith(HERE) || !existsSync(p) || statSync(p).isDirectory()) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'Content-Type': TYPES[extname(p)] || 'application/octet-stream' }); res.end(readFileSync(p)); }).listen(PORT);
// GPU check before any frame is written: a launch whose WebGL comes up broken renders pure black frames (seen Dec 12 after a reboot).
// Try launch setups in turn; keep the first whose test frame of a lit moment is not black. Everything goes to render_log.txt too.
const LOG = join(HERE, 'render_log.txt'); const log = (...a) => { const l = a.join(' '); console.log(l); try { appendFileSync(LOG, `${new Date().toISOString()} ${l}\n`); } catch {} };
const SETUPS = [['--ignore-gpu-blocklist', '--enable-gpu', '--use-angle=d3d11', '--enable-gpu-rasterization'], ['--ignore-gpu-blocklist', '--use-angle=default'], ['--ignore-gpu-blocklist', '--use-angle=gl'], []];
const CHANNELS = ['chrome', 'msedge', undefined];
const lumaOf = (pg, url) => pg.evaluate((u) => new Promise((ok) => { const im = new Image(); im.onload = () => { const c = document.createElement('canvas'); c.width = 64; c.height = 114; const x = c.getContext('2d'); x.drawImage(im, 0, 0, 64, 114);
  const d = x.getImageData(0, 0, 64, 114).data; let s = 0; for (let i = 0; i < d.length; i += 4) s += d[i] * 0.3 + d[i + 1] * 0.59 + d[i + 2] * 0.11; ok(s / (d.length / 4)); }; im.onerror = () => ok(-1); im.src = u; }), url);
let b = null, pg = null, gl = 'unknown';
outer: for (const args of SETUPS) for (const channel of CHANNELS) {
  const tag = `${channel || 'bundled chromium'} [${args.join(' ') || 'no flags'}]`;
  try { b = await chromium.launch({ args, ...(channel ? { channel } : {}) }); } catch { continue; }
  try { pg = await b.newPage({ viewport: { width: W, height: H } }); pg.on('pageerror', (e) => console.log('ERR', e.message));
    const hasGL = await pg.evaluate(() => { const c = document.createElement('canvas').getContext('webgl2'); return !!c && !c.isContextLost(); });
    if (!hasGL) { log(`GPU check ${tag}: no WebGL2, skipped`); throw new Error('no webgl2'); }
    await pg.goto(`http://127.0.0.1:${PORT}/${JOB.scene}?w=${W}&h=${H}&ss=${SS}`);   // ss=2: drawn at 2160x3840 and scaled down
    await pg.waitForFunction(() => window.READY === true, null, { timeout: 300000 });
    gl = await pg.evaluate(() => { const c = document.createElement('canvas').getContext('webgl2'); const e = c && c.getExtension('WEBGL_debug_renderer_info'); return e ? c.getParameter(e.UNMASKED_RENDERER_WEBGL) : 'no webgl2'; });
    const m = await pg.evaluate(() => window.META), tt = (m.START + m.END) / 2;
    const L = await lumaOf(pg, await pg.evaluate((t) => window.renderAt(t), tt));
    log(`GPU check ${tag}: ${gl}, test frame brightness ${L.toFixed(1)}/255`);
    if (L > 12) { log(`using ${tag}`); break outer; }
  } catch (e) { log(`GPU check ${tag} failed: ${e.message.split('\n')[0]}`); }
  await b.close().catch(() => {}); b = null; pg = null; }
if (!pg) { log('STOPPED: every browser setup rendered black frames. Nothing was written. Restart the PC (or update the graphics driver) and run again.'); srv.close(); process.exit(7); }
console.log(`REALMS ${process.argv[2] || '001'}  graphics:`, gl); if (/swiftshader|llvmpipe|basic render/i.test(gl)) console.log('NOTE: software rendering (no GPU). It will work, just slowly.');
const meta = await pg.evaluate(() => window.META);
const f0 = Math.round(meta.START * FPS), f1 = Math.round(meta.END * FPS);
const inPatch = (f) => !PATCH.length || PATCH.some(([a, b]) => f >= Math.round(a * FPS) && f < Math.round(b * FPS));
let total = 0; for (let f = f0; f < f1; f++) if (inPatch(f)) total++;
const name = (f) => join(FRAMES, `f_${String(f).padStart(5, '0')}.jpg`);
const LIMIT = +process.env.LIMIT || Infinity, GOOD = 30000;   // a real frame is 100-800 KB; a black one about 13 KB, so tiny files are rendered again
let done = 0; for (let f = f0; f < f1; f++) if (inPatch(f) && existsSync(name(f)) && statSync(name(f)).size > GOOD) done++;
console.log(`frames: ${total} total, ${done} already rendered`);
const t0 = Date.now(); let n = 0, dark = 0;
for (let f = f0; f < f1 && n < LIMIT; f++) { if (!inPatch(f) || (existsSync(name(f)) && statSync(name(f)).size > GOOD)) continue;
  const url = await pg.evaluate((t) => window.renderAt(t), f / FPS); const buf = Buffer.from(url.split(',')[1], 'base64'); writeFileSync(name(f), buf); n++; done++;
  dark = buf.length < GOOD ? dark + 1 : 0; if (dark >= 240) { log(`STOPPED at frame ${f}: 10 s of black frames in a row, the GPU has stopped drawing. Run again to resume.`); await b.close(); srv.close(); process.exit(8); }
  if (n % 48 === 0) { const per = (Date.now() - t0) / 1000 / n, left = (total - done) * per;
    console.log(`${done}/${total} frames (${(100 * done / total).toFixed(1)}%), ${per.toFixed(2)} s/frame, about ${(left / 3600).toFixed(1)} h left`); } }
await b.close(); srv.close();
if (n >= LIMIT) { console.log('LIMIT reached (test run)'); process.exit(0); }
console.log('all frames rendered; encoding');
if (PATCH.length) { for (const [a, b] of PATCH) { const fa = Math.round(a * FPS), out = FINAL.replace(/\.mp4$/, `_patch_${a}-${b}.mp4`);
    const r = spawnSync('ffmpeg', ['-y', '-framerate', String(FPS), '-start_number', String(fa), '-i', join(FRAMES, 'f_%05d.jpg'), '-frames:v', String(Math.round(b * FPS) - fa),
      '-c:v', 'libx264', '-preset', 'slow', '-crf', '14', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', out], { stdio: 'inherit' });
    if (r.status !== 0) { console.error('ffmpeg failed'); process.exit(6); } console.log('PATCH DONE:', out); }
  rmSync(FRAMES, { recursive: true, force: true }); process.exit(0); }
const missing = []; for (let f = f0; f < f1; f++) if (!existsSync(name(f))) missing.push(f); if (missing.length) { console.error('missing frames:', missing.slice(0, 10)); process.exit(4); }
if (!existsSync(AUDIO)) { console.error('song not found:', AUDIO); process.exit(5); }
const audioArgs = JOB.audioCopy ? ['-c:a', 'copy'] : ['-c:a', 'aac', '-b:a', '320k', '-ar', '48000'];
const ff = spawnSync('ffmpeg', ['-y', '-framerate', String(FPS), '-start_number', String(f0), '-i', join(FRAMES, 'f_%05d.jpg'), '-i', AUDIO,
  '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'libx264', '-preset', 'slow', '-crf', '14', '-profile:v', 'high', '-pix_fmt', 'yuv420p',
  '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', ...audioArgs, '-shortest', '-movflags', '+faststart', FINAL], { stdio: 'inherit' });
if (ff.status !== 0) { console.error('ffmpeg failed'); process.exit(6); }
console.log('DONE:', FINAL);
rmSync(FRAMES, { recursive: true, force: true }); console.log('frames removed to free disk space');   // the video is the keeper; frames run to several GB
