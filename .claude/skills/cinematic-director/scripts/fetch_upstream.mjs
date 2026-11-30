#!/usr/bin/env node
// Clones the pinned upstream commit into ./upstream (git-ignored). Ask the user before the first run on a machine.
import { execFileSync } from 'node:child_process';
import { existsSync, mkdirSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const REPO = 'https://github.com/wuwangzhang1216/DirectorSKILL.git';
const COMMIT = 'c65ae0d14457053efb1e354c7e7f7e120d97fad1';
const dir = join(dirname(fileURLToPath(import.meta.url)), '..', 'upstream');
const git = (...a) => execFileSync('git', a, { stdio: 'inherit' });

if (!existsSync(join(dir, '.git'))) {
  mkdirSync(dir, { recursive: true });
  git('init', '-q', dir);
  git('-C', dir, 'remote', 'add', 'origin', REPO);
}
git('-C', dir, 'fetch', '-q', '--depth', '1', 'origin', COMMIT);
git('-C', dir, 'checkout', '-q', '--detach', COMMIT);
console.log(`cinematic-director: upstream at ${COMMIT.slice(0, 8)} in ${dir}`);
