#!/usr/bin/env node
// Clones the pinned cinetic commit into ./upstream (git-ignored). Ask the user before the first run on a machine.
// Only skills/cinetic-studio/scripts, references and assets are used. Never install the upstream plugin or
// run `npx skills add`: the hub calls the Studio scripts directly through the wrappers in this folder.
import { execFileSync } from 'node:child_process';
import { existsSync, mkdirSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const REPO = 'https://github.com/Leonxlnx/cinetic.git';
const COMMIT = '3f7836b6b7b49f09c4b9768d8930b1ca8004164b';
const dir = join(dirname(fileURLToPath(import.meta.url)), '..', 'upstream');
const git = (...a) => execFileSync('git', a, { stdio: 'inherit' });

if (!existsSync(join(dir, '.git'))) {
  mkdirSync(dir, { recursive: true });
  git('init', '-q', dir);
  git('-C', dir, 'remote', 'add', 'origin', REPO);
}
git('-C', dir, 'fetch', '-q', '--depth', '1', 'origin', COMMIT);
git('-C', dir, 'checkout', '-q', '--detach', COMMIT);
console.log(`cinetic: upstream at ${COMMIT.slice(0, 8)} in ${dir}`);
