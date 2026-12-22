/**
 * Style profile (docs/FREE_EDIT.md): measure our best pieces, then compare a new cut with them. Free, local.
 *
 *   npm run style -- learn style/ndch-winners.sources.json      measure the references, write the profile beside it
 *   npm run style -- check <cut.mp4> [--profile style/ndch-winners.json]
 *   npm run style -- measure <video.mp4>                        numbers only
 *
 * The sources file lists our own renders: { "name", "references": [{ "name", "file" or "url", "why" }] }.
 * `check` advises and always exits 0; the release gate (rule 37) is what blocks.
 */
import { createWriteStream, existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { basename, join } from 'node:path';
import { Readable } from 'node:stream';
import { pipeline } from 'node:stream/promises';
import { buildProfile, compareToProfile, measureStyle, type ReferenceRecord, type StyleProfile } from '../lib/style-profile.ts';

export const DEFAULT_PROFILE = 'style/ndch-winners.json';
const OUR_RELEASES = /^https:\/\/github\.com\/NDCHVISION\/[\w.-]+\/releases\/download\//i;

interface Source { name: string; file?: string; url?: string; why: string }

async function local(s: Source): Promise<string> {
  if (s.file) { if (!existsSync(s.file)) throw new Error(`${s.name}: ${s.file} not found`); return s.file; }
  if (!s.url || !OUR_RELEASES.test(s.url)) throw new Error(`${s.name}: give a repo file, or a url on an NDCHVISION GitHub release (our own renders only)`);
  const dir = join('renders', 'style-refs'), out = join(dir, basename(new URL(s.url).pathname));
  if (existsSync(out)) return out;
  mkdirSync(dir, { recursive: true });
  const r = await fetch(s.url);
  if (!r.ok || !r.body) throw new Error(`${s.name}: download failed (${r.status})`);
  await pipeline(Readable.fromWeb(r.body as never), createWriteStream(out));
  return out;
}

async function main(): Promise<void> {
  const [cmd, target, ...rest] = process.argv.slice(2);
  if (!cmd || !target) throw new Error('usage: style learn <sources.json> | check <cut.mp4> [--profile p.json] | measure <video.mp4>');
  if (cmd === 'measure') { console.log(JSON.stringify(measureStyle(target), null, 2)); return; }
  if (cmd === 'learn') {
    const src = JSON.parse(readFileSync(target, 'utf8')) as { name: string; references: Source[] };
    const refs: ReferenceRecord[] = [];
    for (const s of src.references) {
      const path = await local(s);
      console.log(`measuring ${s.name}`);
      refs.push({ name: s.name, file: s.file ?? s.url!, why: s.why, metrics: measureStyle(path) });
    }
    const profile = buildProfile(src.name, refs, new Date().toISOString().slice(0, 10));
    const out = target.replace(/\.sources\.json$/, '.json');
    if (out === target) throw new Error('name the sources file <profile>.sources.json');
    writeFileSync(out, JSON.stringify(profile, null, 2) + '\n');
    for (const [k, b] of Object.entries(profile.bands)) console.log(`  ${k}: ${b.low} to ${b.high}, target ${b.target}${b.clamped ? ` [held to ${b.clamped}]` : ''}`);
    console.log(`wrote ${out}`);
    return;
  }
  if (cmd === 'check') {
    const i = rest.indexOf('--profile');
    const profile = JSON.parse(readFileSync(i >= 0 ? rest[i + 1] : DEFAULT_PROFILE, 'utf8')) as StyleProfile;
    const notes = compareToProfile(measureStyle(target), profile);
    console.log(`Style check against ${profile.name} (${profile.references.length} references, advice only)`);
    for (const n of notes) console.log(`  ${n.inBand ? '✓' : '·'} ${n.text}`);
    return;
  }
  throw new Error(`unknown command ${cmd}`);
}

main().catch((e) => { console.error(`style: ${(e as Error).message}`); process.exit(1); });
