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
// Every check the gate runs today. A report from an older checker doesn't count: the scene has not been tested for
// what the owner caught in the REALMS 002 render (Dec 14): feet through treads, walls and doors walked through, hands
// nowhere near what they hold, a frame filled by the set. Q7-Q11 exist so those never reach him again.
const CHECKS = ['Q1', 'Q2', 'Q3', 'Q4', 'Q5', 'Q6', 'Q7', 'Q8', 'Q9', 'Q10', 'Q11', 'Q12'];
// Scenes whose committed report predates Q7-Q11. Each says why; render_pc.mjs and render_realms.mjs refuse them anyway.
const OLD_CHECKER: Record<string, string> = {
  'realms_001.html': 'passed Q1-Q6 on 2026-12-13; needs QC.scene/THREE/frame hooks and a Q7-Q11 pass before any re-render',
  'realms_002B.html': 'passed Q1-Q6 on 2026-12-13; needs QC.scene/THREE/frame hooks and a Q7-Q11 pass before its Dec 30 release',
  'realms_003.html': 'passed Q1-Q6 on 2026-12-12; needs QC.scene/THREE/frame hooks and a Q7-Q11 pass before its Jan 6 release',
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
    const need = OLD_CHECKER[f] ? CHECKS.slice(0, 6) : CHECKS;
    for (const k of need) assert.ok(k in r.checks, `${f}: QC report lacks ${k} (run the current qc_circuit.mjs)`);
    if (!OLD_CHECKER[f]) {
      // a scene where he handles things or walks through doors says so, so Q8 and Q9 test them
      const txt = src.toString('utf8');
      assert.match(txt, /contacts: /, `${f}: window.QC must list what his hands hold (contacts), [] if nothing`);
      assert.match(txt, /doors: /, `${f}: window.QC must list the doors he passes (doors), [] if none`);
    }
  }
});

test('the plate renderer keeps its QC gate', () => {
  const drv = readFileSync(join(DIR, 'render_realms.mjs'), 'utf8');
  assert.match(drv, /REFUSED: .* has no passing QC/);
  assert.match(drv, /Math\.max\(\+w, \+h\) >= 1080/);
});

test('scenes on the old checker are few, explained and dated', () => {
  for (const [f, why] of Object.entries(OLD_CHECKER)) assert.match(why, /20\d\d-\d\d-\d\d.*before/, `${f}: say when it passed and what it needs before release`);
});

test('the PC renderer refuses a scene without a passing, current QC report', () => {
  const pc = readFileSync(join(DIR, 'pc_render', 'render_pc.mjs'), 'utf8');
  assert.match(pc, /REFUSED: .* has no passing quality check/);
  assert.match(pc, /Q12/, 'render_pc.mjs must refuse reports from before Q7-Q12');
});

test('the QC script keeps its thresholds', () => {
  const qc = readFileSync(join(DIR, 'qc_circuit.mjs'), 'utf8');
  assert.match(qc, /m > 0\.35/, 'Q4 snap limit is 0.35 m per frame at 24 fps');
  assert.match(qc, /inF \/ n < 0\.8/, 'Q6 framing needs 80%');
  assert.match(qc, /res\.height >= 1\.6 && res\.height <= 2\.0/, 'Q2 height 1.6-2.0 m');
  assert.match(qc, /ToeBase[^\n]*-0\.01/, 'Q7 feet must be 1 cm inside a solid to count (standing on it is fine)');
  assert.match(qc, /\.max \|\| 0\.10|max = 0\.10|0\.10\)/, 'Q8 contact within 10 cm by default');
  assert.match(qc, /min \?\? 0\.6|\|\| 0\.6/, 'Q9 a door must be 60% open');
  assert.match(qc, /hi > 0\.25 \|\| wash > 0\.6/, 'Q10 white-out limits');
  assert.match(qc, /mean < 0\.05 && p90 < 0\.08/, 'Q10 too dark to read: mean 0.05, p90 0.08');
  assert.match(qc, /dimRun === 3/, 'Q10 dark for 1.5 s');
  assert.match(qc, /near \/ 35 >= 0\.4/, 'Q11 lens: 40% of the frame within 0.4 m');
  assert.match(qc, /full \/ 35 >= 0\.8/, 'Q11 lens: 80% of the frame within 1.0 m');
  assert.match(qc, /run === 2/, 'Q11 hidden for 0.5 s');
  assert.match(qc, /Hips\|Spine2\|Head/, 'Q12 tests hips, chest and head against every mesh');
  assert.match(qc, /t \+= 1 \/ 12/, 'Q12 samples 12 times a second');
  assert.match(qc, /rc\.far = 0\.2/, 'Q12 a foot has a surface within 15 cm (ray from 5 cm above the toe, 20 cm long)');
});

test('002 scene build refuses code hidden inside a // comment (CIRCUIT_QUALITY P10, P11)', () => {
  const b = readFileSync(join(DIR, '../../realms/tracks/002_SOVEREIGN/mv/run/build_scene.py'), 'utf8');
  assert.match(b, /node", "--check"/, 'the module script must parse');
  assert.match(b, /code inside a \/\/ comment/, 'a comment that swallowed code fails the build');
});
