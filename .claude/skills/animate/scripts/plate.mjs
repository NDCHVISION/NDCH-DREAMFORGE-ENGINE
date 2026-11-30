#!/usr/bin/env node
// NDCH: render an animate piece straight to an H.264 picture plate, with no PNG frames on disk and no audio.
// The song's binaural master is added later by the REALMS mux, so this never touches the sound.
//
//   node .claude/skills/animate/scripts/plate.mjs <piece dir> <out.mp4> [--format 16:9|9:16] [--workers 4] [--from N] [--to N]
//   node .claude/skills/animate/scripts/plate.mjs <piece dir> --stills 5,37.5,90 <out dir> [--format 9:16]
//
// Frames are drawn by the page's window.renderFrame(t) in Playwright (installed in the project, not globally),
// piped as PNG into ffmpeg in order, and encoded once at CRF 12 (a master for Remotion to lay captions over).
import { createRequire } from 'node:module';
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

const require = createRequire(path.join(process.cwd(), 'package.json'));
const { chromium } = require('playwright');
const argv = process.argv.slice(2);
const opt = (n, d) => { const i = argv.indexOf('--' + n); return i >= 0 ? argv[i + 1] : d; };
const ROOT = path.resolve(argv[0]);
const FORMAT = opt('format', '16:9');
const stills = opt('stills', null);
const url = pathToFileURL(path.join(ROOT, 'index.html')).href + '?export=1&format=' + encodeURIComponent(FORMAT);

const browser = await chromium.launch();
const probe = await browser.newPage();
await probe.goto(url);
await probe.waitForFunction(() => typeof window.renderFrame === 'function' && window.TIMELINE);
const meta = await probe.evaluate(() => ({ frames: window.TIMELINE.frames, fps: window.TIMELINE.fps, w: window.TIMELINE.width, h: window.TIMELINE.height }));
await probe.close();
const context = await browser.newContext({ viewport: { width: meta.w, height: meta.h }, deviceScaleFactor: 1 });
async function openPage() {
  const page = await context.newPage();
  page.on('pageerror', (e) => { console.error('PAGE ERROR:', e.message); process.exitCode = 1; });
  await page.goto(url);
  await page.waitForFunction(() => typeof window.renderFrame === 'function' && window.TIMELINE);
  return page;
}
const grab = (page, fi) => page.evaluate((i) => { window.renderFrame(i / window.TIMELINE.fps); return document.getElementById('c').toDataURL('image/png').split(',')[1]; }, fi);

if (stills) {
  const out = path.resolve(argv[argv.indexOf('--stills') + 2]);
  fs.mkdirSync(out, { recursive: true });
  const page = await openPage();
  for (const s of stills.split(',')) {
    const fi = Math.round(Number(s) * meta.fps);
    const f = path.join(out, `${FORMAT.replace(':', 'x')}_${String(Number(s).toFixed(1)).padStart(6, '0')}.png`);
    fs.writeFileSync(f, Buffer.from(await grab(page, fi), 'base64'));
    console.log(f);
  }
  await browser.close();
  process.exit(process.exitCode || 0);
}

const outFile = path.resolve(argv[1]);
const from = parseInt(opt('from', '0'), 10), to = Math.min(parseInt(opt('to', String(meta.frames - 1)), 10), meta.frames - 1);
const workers = parseInt(opt('workers', '4'), 10);
console.log(`${FORMAT} ${meta.w}x${meta.h}, frames ${from}..${to} of ${meta.frames} @ ${meta.fps} fps -> ${outFile}`);
const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'png', '-framerate', String(meta.fps), '-i', '-',
  '-c:v', 'libx264', '-preset', 'medium', '-crf', '12', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
  '-r', String(meta.fps), '-movflags', '+faststart', outFile], { stdio: ['pipe', 'inherit', 'inherit'] });
const pages = []; for (let i = 0; i < workers; i++) pages.push(await openPage());
let nextIn = from, nextOut = from; const ready = new Map(); const t0 = Date.now();
const write = (buf) => new Promise((res) => (ff.stdin.write(buf) ? res() : ff.stdin.once('drain', res)));
async function drain() {
  while (ready.has(nextOut)) { const b = ready.get(nextOut); ready.delete(nextOut); await write(b); nextOut++;
    if ((nextOut - from) % 240 === 0) { const ms = (Date.now() - t0) / (nextOut - from); console.log(`  ${nextOut - from}/${to - from + 1}  ${ms.toFixed(0)} ms/frame, ~${((to - nextOut) * ms / 60000).toFixed(1)} min left`); } }
}
let draining = Promise.resolve();
await Promise.all(pages.map(async (page) => {
  while (nextIn <= to) {
    while (ready.size > workers * 6) await new Promise((r) => setTimeout(r, 20));   // keep memory bounded
    const fi = nextIn++;
    ready.set(fi, Buffer.from(await grab(page, fi), 'base64'));
    draining = draining.then(drain);
  }
}));
await draining; await drain();
ff.stdin.end();
await new Promise((r) => ff.on('close', r));
await browser.close();
console.log(`done in ${((Date.now() - t0) / 60000).toFixed(1)} min: ${outFile}`);
