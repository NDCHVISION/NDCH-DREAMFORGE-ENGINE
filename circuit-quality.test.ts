// CIRCUIT_QUALITY.md, enforced: a CIRCUIT scene can't change without its pre-render QC passing again, and the plate
// renderer can't lose its gate. (qc_circuit.mjs runs the scene in a browser; this test checks its committed report.)
import test from 'node:test';
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { existsSync, readdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';

const DIR = 'freq/circuit';
// Scenes that may not expose window.QC yet. Each entry says why. Their plates stay blocked by render_realms.mjs anyway.
const PENDING: Record<string, string> = {
  'realms_001.html': 'rebuild in progress since 2026-12-07; add window.QC and pass qc_circuit.mjs before its plates render',
};
const scenes = readdirSync(DIR).filter((f) => /^realms_.*\.html$/.test(f) && !f.endsWith('.src.html'));

test('every CIRCUIT scene exposes the QC hooks (window.QC) or is listed as pending with a reason', () => {
  for (const f of scenes) {
    const src = readFileSync(join(DIR, f), 'utf8');
    if (src.includes('window.QC')) continue;
    assert.ok(PENDING[f] && PENDING[f].length > 20, `${f} must expose window.QC (CIRCUIT_QUALITY.md, rule C1)`);
  }
});

test('every scene with QC hooks has a passing report for its exact current contents', () => {
  for (const f of scenes) {
    const src = readFileSync(join(DIR, f));
    if (!src.toString('utf8').includes('window.QC')) continue;
    const rep = join(DIR, 'qc', f.replace(/\.html$/, '.qc.json'));
    assert.ok(existsSync(rep), `${f}: run "node qc_circuit.mjs ${f}" in ${DIR} and commit ${rep}`);
    const r = JSON.parse(readFileSync(rep, 'utf8'));
    const sha = createHash('sha256').update(src).digest('hex');
    assert.equal(r.sha256, sha, `${f} changed since its QC ran: run "node qc_circuit.mjs ${f}" again and commit the report`);
    assert.equal(r.pass, true, `${f} failed QC: ${JSON.stringify(r.checks)}`);
    for (const k of ['Q1', 'Q2', 'Q3', 'Q4', 'Q5', 'Q6']) assert.ok(k in r.checks, `${f}: QC report lacks ${k}`);
  }
});

test('the plate renderer keeps its QC gate', () => {
  const drv = readFileSync(join(DIR, 'render_realms.mjs'), 'utf8');
  assert.match(drv, /REFUSED: .* has no passing QC/);
  assert.match(drv, /Math\.max\(\+w, \+h\) >= 1080/);
});

test('the QC script keeps its thresholds', () => {
  const qc = readFileSync(join(DIR, 'qc_circuit.mjs'), 'utf8');
  assert.match(qc, /m > 0\.35/, 'Q4 snap limit is 0.35 m per frame at 24 fps');
  assert.match(qc, /inF \/ n < 0\.8/, 'Q6 framing needs 80%');
  assert.match(qc, /res\.height >= 1\.6 && res\.height <= 2\.0/, 'Q2 height 1.6-2.0 m');
});
