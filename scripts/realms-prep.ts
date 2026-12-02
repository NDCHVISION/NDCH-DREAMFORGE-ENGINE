/**
 * Prepare one REALMS track from the repository root, so a fresh clone can rerun the timing and the QC.
 *
 *   npm run realms:prep -- 004              writes remotion/public/realms/004_GENESIS/song.json (git-ignored)
 *   npm run realms:prep -- 004 --save       …and copies it to realms/tracks/004_GENESIS/mv/song.json (committed)
 *
 * Runs remotion/scripts/realms-prep.mjs from remotion/ (ffmpeg only; Remotion itself is not needed). Then compares the
 * result with the committed realms/tracks/<NNN>_<REALM>/mv/song.json, the copy the renders were made from, and says
 * whether they match. A "video" world (an animate plate, e.g. 001) needs its rendered plates to render; when they are
 * missing, prep runs with --no-plates and the comparison ignores realm.plates, which QC never reads.
 */
import { execFileSync } from 'node:child_process';
import { copyFileSync, existsSync, readFileSync, readdirSync } from 'node:fs';
import { join, resolve } from 'node:path';

const args = process.argv.slice(2);
const want = args.find((a) => !a.startsWith('--'));
const save = args.includes('--save');
const tracksDir = resolve('realms', 'tracks');
const id = want && readdirSync(tracksDir).find((d) => d.split('_')[0].toUpperCase() === want.toUpperCase().padStart(3, '0'));
if (!id) {
  console.error('Usage: npm run realms:prep -- <NNN> [--save]   e.g. npm run realms:prep -- 004');
  process.exit(1);
}
const trackDir = join(tracksDir, id);
const realm = JSON.parse(readFileSync(join(trackDir, 'mv', 'realm.json'), 'utf8'));
const platesMissing = realm.world === 'video' && ['full', 'vertical'].some((k) => !realm.plates?.[k] || !existsSync(resolve(realm.plates[k])));
if (platesMissing) console.warn(`${id}: rendered plates not found (${realm.plates?.full ?? '?'}); preparing with --no-plates.`);

execFileSync('node', ['scripts/realms-prep.mjs', trackDir, ...(platesMissing ? ['--no-plates'] : [])], { cwd: resolve('remotion'), stdio: 'inherit' });

const made = join('remotion', 'public', 'realms', id, 'song.json');
const committed = join(trackDir, 'mv', 'song.json');
if (save) {
  if (platesMissing) {
    console.error(`--save refused: ${made} was made without plates; render the plates first so the committed copy is the one Remotion reads.`);
    process.exit(1);
  }
  copyFileSync(made, committed);
  console.log(`saved ${committed}`);
} else if (existsSync(committed)) {
  const strip = (s: { realm?: { plates?: unknown } }) => JSON.stringify({ ...s, realm: { ...s.realm, plates: undefined } });
  const a = strip(JSON.parse(readFileSync(made, 'utf8')));
  const b = strip(JSON.parse(readFileSync(committed, 'utf8')));
  if (a === b) console.log(`${made} matches the committed ${committed}${platesMissing ? ' (plates aside)' : ''}.`);
  else {
    console.error(`${made} differs from the committed ${committed}: the inputs or the prep changed since the render.`);
    process.exit(1);
  }
}
