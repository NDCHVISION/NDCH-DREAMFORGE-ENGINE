/**
 * Free edit lane (docs/FREE_EDIT.md): raw clips to a finished 1080x1920 cut. No timeline, no paid tool.
 *
 *   npm run edit -- plan <clip|folder> ... --id <name> [--kind talking|montage] [--voice v.wav] [--words w.json]
 *                   [--music m.mp3] [--length 30] [--profile style/ndch-winners.json] [--model base.en]
 *   npm run edit -- render renders/edits/<name>/edit.json [--draft]
 *
 * plan   listens, measures, and drafts renders/edits/<name>/edit.json plus a sheet.jpg of every shot. Nothing is rendered.
 * render builds exactly what edit.json says, masters it, then reports the release gate and the style check.
 *        --draft encodes fast and skips mastering, for checking a change; never post a draft.
 *        Exit 1 when a gate check fails: fix edit.json and render again. Raw files are never changed.
 */
import { execFileSync, spawnSync } from 'node:child_process';
import { existsSync, mkdirSync, readFileSync, readdirSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { basename, extname, join, resolve } from 'node:path';
import { buildAssDocument, parseSubtitleStyle } from '../lib/ass-subtitles.ts';
import { captionColourProblems, measureCueBands, withScrims } from '../lib/caption-law.ts';
import {
  FPS, TARGET_CEILING_SECS, VOICE_TAIL_SECS, cuesFromWords, editProblems, editSecs, frameFilter, lineStarts, planMontage, planTalking,
  retimeWords, snap, speechFilter, toSrt, type EditList, type RawClip, type Word,
} from '../lib/free-edit.ts';
import { probeVideo } from '../lib/pickup.ts';
import { captionCopyCheck, captionSyncCheck, holdCheck, hookTextCheck, measureCompositions, measureMotion, stallCheck, voiceGapCheck } from '../lib/release-gate.ts';
import { compareToProfile, measureStyle, type StyleProfile } from '../lib/style-profile.ts';
import { buildTransitionGraph, clipLengthsWithTransitions, resolveTransitionKinds, resolveTransitions, transitionVarietyProblems } from '../lib/transitions.ts';

const VIDEO = new Set(['.mp4', '.mov', '.m4v', '.mkv', '.webm']);
const PROFILE = 'style/ndch-winners.json';
const ff = (args: string[]) => execFileSync('ffmpeg', ['-v', 'error', '-y', ...args], { stdio: ['ignore', 'inherit', 'inherit'] });
const readJson = <T>(p: string) => JSON.parse(readFileSync(p, 'utf8')) as T;

const VALUE_FLAGS = ['id', 'kind', 'voice', 'words', 'music', 'length', 'profile', 'model'];
function parse(args: string[]): { files: string[]; opt: Record<string, string> } {
  const files: string[] = [], opt: Record<string, string> = {};
  for (let i = 0; i < args.length; i++) {
    if (!args[i].startsWith('--')) { files.push(args[i]); continue; }
    const k = args[i].slice(2);
    if (k === 'draft') { opt.draft = 'yes'; continue; }
    if (!VALUE_FLAGS.includes(k)) throw new Error(`unknown option --${k}`);
    if (args[i + 1] === undefined) throw new Error(`--${k} needs a value`);
    opt[k] = args[++i];
  }
  return { files, opt };
}

function listen(what: 'words' | 'beats', file: string, model?: string): unknown {
  const r = spawnSync('python3', ['-I', 'scripts/edit_listen.py', what, file, ...(model ? ['--model', model] : [])], { encoding: 'utf8', maxBuffer: 1 << 28 });
  if (r.status !== 0) throw new Error(`could not listen to ${file}: ${(r.stderr ?? '').trim().split('\n').pop()}`);
  return JSON.parse(r.stdout.trim().split('\n').pop()!);
}

function gather(inputs: string[]): string[] {
  const out = inputs.flatMap((p) => {
    if (!existsSync(p)) throw new Error(`${p} not found`);
    if (!statSync(p).isDirectory()) return [p];
    return readdirSync(p).filter((f) => VIDEO.has(extname(f).toLowerCase())).sort((a, b) => a.localeCompare(b, 'en', { numeric: true })).map((f) => join(p, f));
  });
  if (!out.length) throw new Error('no video clips found');
  return out.map((p) => resolve(p));
}

/** One frame from the middle of every shot, in order, so the draft can be judged before rendering. */
function sheet(e: EditList, path: string): void {
  const n = e.segments.length, cols = Math.min(6, n), args: string[] = [];
  for (const s of e.segments) args.push('-ss', String((s.in + s.out) / 2), '-i', s.src);
  const cells = e.segments.map((s, i) => `[${i}:v]${frameFilter(s)},trim=end_frame=1,scale=216:384[k${i}]`);
  const at = e.segments.map((_, i) => `${(i % cols) * 216}_${Math.floor(i / cols) * 384}`).join('|');
  const join_ = n > 1 ? `${e.segments.map((_, i) => `[k${i}]`).join('')}xstack=inputs=${n}:layout=${at}:fill=black[o]` : '[k0]null[o]';
  ff([...args, '-filter_complex', `${cells.join(';')};${join_}`, '-map', '[o]', '-frames:v', '1', '-q:v', '3', path]);
}

function plan(args: string[]): void {
  const { files, opt } = parse(args);
  if (!files.length || !opt.id) throw new Error('usage: edit plan <clip|folder> ... --id <name> [--kind talking|montage] [--voice f] [--music f]');
  if (!/^[A-Za-z0-9_-]+$/.test(opt.id)) throw new Error('--id may only use letters, digits, - and _');
  const clips = gather(files);
  const kind = (opt.kind ?? (opt.voice || opt.music && !clips.every((c) => probeVideo(c).hasAudio) ? 'montage' : 'talking')) as EditList['kind'];
  if (kind !== 'talking' && kind !== 'montage') throw new Error('--kind must be talking or montage');
  const dir = join('renders', 'edits', opt.id), file = join(dir, 'edit.json');
  if (existsSync(file)) throw new Error(`${file} exists. Edit it, delete it, or use another --id`);

  const base = { id: opt.id, kind, fps: FPS, ...(opt.music ? { music: { file: resolve(opt.music), startSecs: 0, gainDb: 0 } } : {}) };
  const look = { enabled: true, text: '#F5F2EB', highlight: '#E9C46A', highlight_words: [] as string[] };
  let e: EditList;
  if (kind === 'talking') {
    const parts = clips.map((src) => {
      const words = listen('words', src, opt.model) as Word[];
      return { src, words, ...planTalking(src, words, probeVideo(src).durationSecs) };
    });
    const segments = parts.flatMap((p) => p.segments);
    e = { ...base, segments, dropped: parts.flatMap((p) => p.dropped), captions: { ...look, words: retimeWords(segments, Object.fromEntries(parts.map((p) => [p.src, p.words]))) } };
    const raw = clips.reduce((t, c) => t + probeVideo(c).durationSecs, 0);
    console.log(`${raw.toFixed(1)} s raw, ${editSecs(e).toFixed(1)} s kept, ${e.segments.length} pieces`);
    for (const d of e.dropped) console.log(`  out: ${basename(d.src)} ${d.in.toFixed(2)} to ${d.out.toFixed(2)} (${d.reason}) "${d.text ?? ''}"`);
  } else {
    if (!opt.voice && !opt.music) throw new Error('a montage needs --voice, --music or both');
    const words = opt.voice ? (opt.words ? readJson<Word[]>(opt.words) : (listen('words', opt.voice, opt.model) as Word[])) : [];
    if (opt.voice && !words.length) throw new Error('no words found in the voice file');
    const total = snap(words.length ? words[words.length - 1].endSeconds + VOICE_TAIL_SECS : Number(opt.length ?? 30));
    if (!(total > 0)) throw new Error('--length must be a number of seconds');
    const profile = opt.profile ?? PROFILE;
    if (!existsSync(profile)) throw new Error(`${profile} not found: run npm run style -- learn first`);
    const target = readJson<StyleProfile>(profile).bands.typicalShotSecs.target;
    const anchors = words.length ? lineStarts(words) : (listen('beats', opt.music!) as number[]);
    const raw: RawClip[] = clips.map((src) => ({ src, secs: probeVideo(src).durationSecs - 1 / FPS, motion: measureMotion(src) }));
    const draft = planMontage(total, target, anchors, raw);
    e = {
      ...base, segments: draft, dropped: [], clip_transitions: [],
      ...(opt.voice ? { voice: { file: resolve(opt.voice), words } } : {}), captions: { ...look, enabled: words.length > 0, words },
    };
    console.log(`${total.toFixed(1)} s, ${e.segments.length} shots, aiming near ${Math.min(target, TARGET_CEILING_SECS)} s a shot (${target} s in ${profile})`);
    let t = 0;
    e.segments.forEach((s, i) => { const d = s.out - s.in; console.log(`  ${String(i + 1).padStart(2)} ${t.toFixed(2)} to ${(t + d).toFixed(2)}  ${basename(s.src)} from ${s.in.toFixed(2)}${s.zoom !== 1 ? `, in ${s.zoom}x` : ''}${s.push ? `, push ${s.push}` : ''}`); t += d; });
  }
  mkdirSync(dir, { recursive: true });
  writeFileSync(file, JSON.stringify(e, null, 1) + '\n');
  sheet(e, join(dir, 'sheet.jpg'));
  console.log(`wrote ${file} and sheet.jpg. Read both, correct the edit list, then: npm run edit -- render ${file}`);
}

function render(args: string[]): void {
  const { files, opt } = parse(args);
  if (files.length !== 1) throw new Error('usage: edit render <edit.json>');
  const e = readJson<EditList>(files[0]);
  const srcs = [...new Set((e.segments ?? []).map((s) => s.src))];
  const info = Object.fromEntries(srcs.filter((s) => existsSync(s)).map((s) => [s, probeVideo(s)]));
  const problems = [
    ...editProblems(e, Object.fromEntries(Object.entries(info).map(([k, v]) => [k, v.durationSecs]))),
    ...(e.captions.enabled ? captionColourProblems({ color: e.captions.text, highlight: e.captions.highlight }) : []),
    ...transitionVarietyProblems(e.clip_transitions),
    ...(e.kind === 'talking' ? srcs.filter((s) => info[s] && !info[s].hasAudio).map((s) => `${s} has no sound`) : []),
  ];
  if (problems.length) throw new Error(`edit.json needs fixing:\n  - ${problems.join('\n  - ')}`);

  const dir = join('renders', 'edits', e.id), tmp = join(dir, 'tmp');
  rmSync(tmp, { recursive: true, force: true });
  mkdirSync(tmp, { recursive: true });
  const draft = !!opt.draft, preset = draft ? 'ultrafast' : 'veryfast';
  const windows = e.segments.map((s) => s.out - s.in), total = editSecs(e);
  const boundary = resolveTransitions(e.clip_transitions, windows.length), lens = clipLengthsWithTransitions(windows, boundary);

  // Picture: each shot at an exact frame count, so sound and picture can't drift apart.
  const parts = e.segments.map((s, i) => {
    const out = join(tmp, `s${String(i).padStart(3, '0')}.mp4`), secs = info[s.src].durationSecs;
    if (lens[i] > secs) throw new Error(`segment ${i + 1}: its blends need ${lens[i].toFixed(2)} s and ${basename(s.src)} is ${secs.toFixed(2)} s long`);
    const at = Math.max(0, Math.min(s.in - (i ? boundary[i - 1] / 2 : 0), secs - lens[i]));
    const frames = Math.max(1, Math.round(lens[i] * e.fps));
    // tpad covers the one frame a rate change can lose at a clip's very end; it never adds more than two.
    ff(['-ss', at.toFixed(4), '-i', s.src, '-an', '-vf', `${frameFilter(s, e.fps, frames)},tpad=stop_mode=clone:stop=2`, '-frames:v', String(frames), '-c:v', 'libx264', '-preset', preset, '-crf', '12', out]);
    return out;
  });
  const picture = join(tmp, 'picture.mp4');
  if (boundary.some((b) => b > 0)) {
    ff([...parts.flatMap((p) => ['-i', p]), '-filter_complex', buildTransitionGraph(lens, boundary, resolveTransitionKinds(e.clip_transitions, windows.length)), '-map', '[vout]', '-c:v', 'libx264', '-preset', preset, '-crf', '12', '-pix_fmt', 'yuv420p', picture]);
  } else {
    writeFileSync(join(tmp, 'list.txt'), parts.map((p) => `file '${basename(p)}'`).join('\n'));
    ff(['-f', 'concat', '-safe', '0', '-i', join(tmp, 'list.txt'), '-c', 'copy', picture]);
  }

  // Sound: speech or voiceover on top, the song ducked under it.
  const inputs: string[] = [], graph: string[] = [];
  const hasVoice = e.kind === 'talking' || !!e.voice;
  if (e.kind === 'talking') { srcs.forEach((s) => inputs.push('-i', s)); graph.push(speechFilter(e.segments, (s) => srcs.indexOf(s))); }
  else if (e.voice) { inputs.push('-i', e.voice.file); graph.push('[0:a]aresample=48000,aformat=channel_layouts=stereo[voice]'); }
  if (e.music) {
    const n = inputs.length / 2, gain = e.music.gainDb ?? 0;
    inputs.push('-ss', String(e.music.startSecs ?? 0), '-i', e.music.file);
    const bed = `[${n}:a]aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=${hasVoice ? -23 : -14}:TP=-2:LRA=11,aresample=48000,volume=${gain}dB,afade=t=out:st=${Math.max(0, total - 0.6).toFixed(2)}:d=0.6[bed]`;
    graph.push(bed);
    if (hasVoice) graph.push('[voice]loudnorm=I=-16:TP=-2:LRA=11,aresample=48000,asplit=2[v1][v2]', '[bed][v2]sidechaincompress=threshold=0.03:ratio=5:attack=15:release=350[duck]', `[v1]apad=whole_dur=${total}[v3]`, '[v3][duck]amix=inputs=2:duration=longest:normalize=0[a]');
  }
  const outLabel = e.music ? (hasVoice ? '[a]' : '[bed]') : '[voice]';
  const sound = join(tmp, 'sound.wav');
  ff([...inputs, '-filter_complex', `${graph.join(';')};${outLabel}apad=whole_dur=${total},atrim=end=${total}[out]`, '-map', '[out]', '-ar', '48000', sound]);

  // Captions to the caption law, with a scrim only where the picture is bright.
  const cues = e.captions.enabled ? cuesFromWords(e.captions.words, total) : [];
  const final = join(dir, `${e.id}_${draft ? 'DRAFT' : 'edit'}.mp4`), srt = join(dir, `${e.id}_captions.srt`);
  const vf: string[] = [];
  if (cues.length) {
    writeFileSync(srt, toSrt(cues));
    const style = parseSubtitleStyle({ color: e.captions.text, highlight: e.captions.highlight, highlight_words: e.captions.highlight_words, backing: e.captions.backing }, 'readable');
    const doc = buildAssDocument(cues, style), ass = join(tmp, 'captions.ass');
    writeFileSync(ass, e.captions.backing ? doc : withScrims(doc, measureCueBands(picture, cues)));
    vf.push('-vf', `ass=${ass}:fontsdir=assets/fonts`);
  }
  ff(['-i', picture, '-i', sound, ...vf, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', preset, '-crf', '12', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '320k', '-t', String(total), final]);
  if (!draft) execFileSync('bash', ['scripts/master-final.sh', final], { stdio: 'inherit' });
  rmSync(tmp, { recursive: true, force: true });

  const until = cues.length ? cues[cues.length - 1].endSeconds : total;
  const gateCues = cues.map((c) => ({ start: c.startSeconds, end: c.endSeconds, text: c.text.replace(/\n/g, ' ') }));
  const gate = [
    ...(cues.length ? [hookTextCheck(gateCues), voiceGapCheck(gateCues), captionCopyCheck(gateCues), captionSyncCheck(gateCues, e.captions.words)] : []),
    holdCheck(measureCompositions(final), until), stallCheck(measureMotion(final), until),
  ];
  const secs = probeVideo(final).durationSecs;
  if (Math.abs(secs - total) > 0.1) throw new Error(`the file is ${secs} s and the edit list says ${total} s`);
  console.log(`\nRelease gate checks (rule 37)`);
  for (const r of gate) { console.log(`  ${r.ok ? '✓' : '✗'} ${r.check}: ${r.detail}`); r.problems.forEach((p) => console.log(`      - ${p}`)); }
  const profile = opt.profile ?? PROFILE;
  const notes = existsSync(profile) ? compareToProfile(measureStyle(final), readJson<StyleProfile>(profile)) : [];
  if (notes.length) { console.log(`Style check (${profile}, advice only)`); notes.forEach((n) => console.log(`  ${n.inBand ? '✓' : '·'} ${n.text}`)); }
  const ok = gate.every((r) => r.ok);
  writeFileSync(join(dir, 'report.json'), JSON.stringify({ file: final, secs, pass: ok, gate, style: notes }, null, 2) + '\n');
  console.log(`\n${ok ? 'PASS' : 'NEEDS FIXING'}: ${final}${draft ? ' (draft: render without --draft before posting)' : ''}`);
  if (!ok) process.exitCode = 1;
}

try {
  const [cmd, ...rest] = process.argv.slice(2);
  if (cmd === 'plan') plan(rest);
  else if (cmd === 'render') render(rest);
  else throw new Error('usage: edit plan <clip|folder> ... --id <name> | edit render <edit.json>');
} catch (err) { console.error(`edit: ${(err as Error).message}`); process.exit(1); }
