/**
 * Copy lint for NDCH written copy (lib/copy-lint.ts).
 *
 *   npm run copy:lint                      draft post kits: errors and warnings
 *   npm run copy:lint -- --all             every post kit, posted and scheduled included (report only for those)
 *   npm run copy:lint -- <file> [...]      any text, .srt or post kit .json file
 *   npm run copy:lint -- --fix             mechanical fixes (dashes, invisible characters) in DRAFT kits, in place
 *   npm run copy:lint -- --quiet           errors only
 *
 * Exit 1 when a draft kit or a named file has an error. Warnings never fail: they are judgement calls.
 */
import { readFileSync, readdirSync, writeFileSync } from 'node:fs';
import { basename, join } from 'node:path';
import { describe, fixCopy, lintCopy } from '../lib/copy-lint.ts';
import { ARTIFACTS_DIR, FREQ_DIR, REALMS_DIR, publicCopy, type ReelPost } from '../lib/post-kit.ts';

const args = process.argv.slice(2);
const flag = (f: string) => args.includes(f);
const files = args.filter((a) => !a.startsWith('--'));
const KIT_DIRS = [join(process.cwd(), 'posts', 'reels'), FREQ_DIR, REALMS_DIR, ARTIFACTS_DIR];

let errors = 0;
let warnings = 0;
const print = (line: string) => console.log(line);

function report(where: string, text: string, blocking: boolean) {
  const r = lintCopy(text);
  for (const f of r.errors) { if (blocking) errors++; print(`  ${blocking ? '✗' : '!'} ${describe(where, f)}`); }
  if (!flag('--quiet')) for (const f of r.warnings) { warnings++; print(`  ~ ${describe(where, f)}`); }
}

function srtText(srt: string): string {
  return srt.split(/\r?\n/).filter((l) => l.trim() && !/^\d+$/.test(l.trim()) && !l.includes('-->')).join('\n');
}

if (files.length) {
  for (const f of files) {
    const raw = readFileSync(f, 'utf8');
    if (f.endsWith('.json')) {
      const p = JSON.parse(raw) as ReelPost;
      for (const [field, v] of publicCopy(p)) report(`${basename(f)}: ${field}`, v, true);
    } else report(basename(f), f.endsWith('.srt') ? srtText(raw) : raw, true);
  }
} else {
  for (const dir of KIT_DIRS)
    for (const name of readdirSync(dir).filter((x) => x.endsWith('.json')).sort()) {
      const path = join(dir, name);
      const p = JSON.parse(readFileSync(path, 'utf8')) as ReelPost;
      const draft = p.status === 'draft';
      if (!draft && !flag('--all')) continue;
      if (draft && flag('--fix')) {
        let changed = false;
        for (const copy of Object.values(p.platforms ?? {}))
          for (const [k, v] of Object.entries(copy ?? {}))
            if (typeof v === 'string') { const t = fixCopy(v); if (t !== v) { (copy as Record<string, string>)[k] = t; changed = true; } }
        if (p.hook_reel) for (const k of ['caption', 'first_comment'] as const)
          if (p.hook_reel[k]) { const t = fixCopy(p.hook_reel[k]!); if (t !== p.hook_reel[k]) { p.hook_reel[k] = t; changed = true; } }
        if (changed) { writeFileSync(path, JSON.stringify(p, null, 2) + '\n'); print(`fixed ${name}`); }
      }
      for (const [field, v] of publicCopy(p)) report(`${name} [${p.status}]: ${field}`, v, draft);
    }
}

print(`\nCopy lint: ${errors} blocking error(s), ${warnings} warning(s)${flag('--all') ? ' (errors on posted/scheduled kits are shown with ! and do not block)' : ''}`);
process.exit(errors ? 1 : 0);
