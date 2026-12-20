import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

import { parseStillsPlan, selectStills, stillsCost, stillFileName } from './lib/stills-plan.ts';

const base = () => ({
  reel_id: 'NDCH_X',
  model: 'gen4_image',
  ratio: '1080:1920',
  stills: [
    { clip: 1, variants: 2, prompt: 'A still.' },
    { clip: 2, variants: 1, prompt: 'Another still.' },
  ],
});

test('valid plan parses; selection and cost', () => {
  const p = parseStillsPlan(base());
  assert.equal(selectStills(p, '').length, 2);
  assert.deepEqual(selectStills(p, '2').map((s) => s.clip), [2]);
  assert.equal(stillsCost(p, selectStills(p, '')), 24);
  assert.equal(stillFileName('NDCH_X', 2, 1), 'NDCH_X_still_clip02_v1.png');
});

test('plan validation rejects bad values', () => {
  assert.throws(() => parseStillsPlan({ ...base(), ratio: '1:1' }), /ratio/);
  assert.throws(() => parseStillsPlan({ ...base(), stills: [{ clip: 1, variants: 9, prompt: 'x' }] }), /variants/);
  assert.throws(() => parseStillsPlan({ ...base(), stills: [{ clip: 1, variants: 1, prompt: 'x'.repeat(1001) }] }), /max 1000/);
  assert.throws(
    () => parseStillsPlan({ ...base(), stills: [{ clip: 1, variants: 1, prompt: 'no tag', references: [{ tag: 'him', path: 'a.png' }] }] }),
    /must mention @him/,
  );
  assert.throws(() => selectStills(parseStillsPlan(base()), '3'), /no still/);
  assert.throws(() => selectStills(parseStillsPlan(base()), '1,'), /separated by commas/);
});

test('the FRAMES stills plan is valid', () => {
  const p = parseStillsPlan(JSON.parse(readFileSync('reels/express/stills/NDCH_030_FRAMES.json', 'utf8')));
  assert.equal(p.reel_id, 'NDCH_030_FRAMES');
  for (const s of p.stills) assert.ok(s.prompt.includes('#F5F2EB'), `clip ${s.clip} keeps the beam colour`);
});

test('casting rule: from 037 every person or hand has a named complexion or heritage (diverse casting, 2026-12-09)', () => {
  // From 037 every still also references the reel's master plate (production rule 2).
  const master = { tag: 'master', path: 'reels/express/stills/refs/NDCH_037_master.jpg' };
  const plan = (reel_id: string, prompt: string) =>
    reel_id >= 'NDCH_037'
      ? { ...base(), reel_id, stills: [{ clip: 1, variants: 1, prompt: `${prompt} Same room as @master.`, references: [master] }] }
      : { ...base(), reel_id, stills: [{ clip: 1, variants: 1, prompt }] };
  assert.throws(() => parseStillsPlan(plan('NDCH_037_X', 'Two bare hands hold a cup.')), /casting rule/);
  assert.throws(() => parseStillsPlan(plan('NDCH_037_X', 'A man in a white shirt stands in the hall.')), /casting rule/, 'a white shirt is not casting');
  parseStillsPlan(plan('NDCH_037_X', 'Two bare hands with warm brown skin hold a cup.'));
  parseStillsPlan(plan('NDCH_037_X', 'A racially ambiguous man stands in the hall.'));
  parseStillsPlan(plan('NDCH_037_X', 'An East Asian man in his fifties stands in the hall.'));
  parseStillsPlan(plan('NDCH_037_X', 'A White woman with pale freckled skin stands in the hall.'));
  parseStillsPlan(plan('NDCH_037_X', 'A Black man with a grey beard stands in the hall.'));
  parseStillsPlan(plan('NDCH_037_X', 'An empty stone hall.'));
  parseStillsPlan(plan('NDCH_036_X', 'Two bare hands hold a cup.')); // earlier reels unchanged
});

test('landscape still ratios cost like their vertical twins', async () => {
  const { stillCostCredits, STILL_RATIOS } = await import('./lib/stills-plan.ts');
  assert.ok((STILL_RATIOS as readonly string[]).includes('1920:1080'));
  assert.equal(stillCostCredits('1920:1080'), 8);
  assert.equal(stillCostCredits('1280:720'), 5);
});

test('master plate: clip 0, marked master, no references, no people; the clips then reference it', () => {
  const masterStill = { clip: 0, variants: 2, master: true, prompt: 'An empty dark stone foundry hall.' };
  parseStillsPlan({ ...base(), reel_id: 'NDCH_037_X', stills: [masterStill] });
  assert.throws(() => parseStillsPlan({ ...base(), reel_id: 'NDCH_037_X', stills: [{ ...masterStill, master: undefined }] }), /positive integer/);
  assert.throws(() => parseStillsPlan({ ...base(), reel_id: 'NDCH_037_X', stills: [{ ...masterStill, clip: 1 }] }), /master plate is clip 0/);
  assert.throws(
    () => parseStillsPlan({ ...base(), reel_id: 'NDCH_037_X', stills: [{ ...masterStill, prompt: 'A @x hall.', references: [{ tag: 'x', path: 'reels/express/stills/refs/NDCH_037_a.jpg' }] }] }),
    /references nothing/,
  );
  assert.throws(() => parseStillsPlan({ ...base(), reel_id: 'NDCH_037_X', stills: [{ ...masterStill, prompt: 'A woman in a foundry.' }] }), /no people/);
  // A clip still without the master is still refused.
  assert.throws(() => parseStillsPlan({ ...base(), reel_id: 'NDCH_037_X', stills: [{ clip: 1, variants: 1, prompt: 'An empty hall.' }] }), /master plate/);
});

test('the SAME IRON stills plan is valid', () => {
  const p = parseStillsPlan(JSON.parse(readFileSync('reels/express/stills/NDCH_037_SAME_IRON.json', 'utf8')));
  assert.equal(p.reel_id, 'NDCH_037_SAME_IRON');
});

// Every committed stills plan must pass the same check the Express Stills workflow runs,
// so a plan that would stop the workflow (e.g. "No people" in a master prompt) fails in CI first.
test('every committed stills plan parses', async () => {
  const { readdirSync } = await import('node:fs');
  const dir = 'reels/express/stills';
  const files = readdirSync(dir).filter((f) => f.endsWith('.json'));
  assert.ok(files.length > 0);
  const failures: string[] = [];
  for (const f of files) {
    try { parseStillsPlan(JSON.parse(readFileSync(`${dir}/${f}`, 'utf8'))); }
    catch (e) { failures.push(`${f}: ${(e as Error).message}`); }
  }
  assert.deepEqual(failures, []);
});

// Every image an i2v plan points at must be committed, or Express Reel stops at the
// plan check (035 BACKWASH's first render did: clip 4's still was on another branch).
test('every i2v plan image exists', async () => {
  const { readdirSync, existsSync } = await import('node:fs');
  const dir = 'reels/express/i2v';
  const missing: string[] = [];
  for (const f of readdirSync(dir).filter((x) => x.endsWith('.json'))) {
    const plan = JSON.parse(readFileSync(`${dir}/${f}`, 'utf8')) as { clips?: Record<string, { image?: string }> };
    for (const [n, c] of Object.entries(plan.clips ?? {})) {
      if (c.image && !existsSync(c.image)) missing.push(`${f} clip ${n}: ${c.image}`);
    }
  }
  assert.deepEqual(missing, []);
});
