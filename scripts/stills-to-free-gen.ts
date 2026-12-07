/**
 * Out of Runway credits: turn a stills plan into a free FLUX.1-schnell request
 * (docs/OUT_OF_CREDITS.md). Writes free-gen/request.json; push it on a branch
 * named free-gen/<anything> to run it. No Runway or other paid credits.
 *
 * Usage: npx tsx scripts/stills-to-free-gen.ts <reels/express/stills/<ID>.json> [clips] [out.json]
 */
import { readFileSync, writeFileSync } from 'node:fs';
import { parseStillsPlan } from '../lib/stills-plan.ts';
import { stillsPlanToFreeGen } from '../lib/credit-fallback.ts';

const [planPath, clips, out = 'free-gen/request.json'] = process.argv.slice(2);
if (!planPath) throw new Error('usage: stills-to-free-gen.ts <plan.json> [clips] [out.json]');
const raw = JSON.parse(readFileSync(planPath, 'utf8'));
parseStillsPlan(raw);
const req = stillsPlanToFreeGen(raw, clips || undefined);
writeFileSync(out, JSON.stringify(req, null, 2) + '\n');
console.log(`wrote ${out}: ${req.jobs.map((j) => `${j.name} x${j.takes}`).join(', ')}`);
console.log(`next: git switch -c free-gen/${req.id} && git add ${out} && git commit -m "free-gen: ${req.id}" && git push -u origin free-gen/${req.id}`);
