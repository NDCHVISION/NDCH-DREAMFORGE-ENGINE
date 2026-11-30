#!/usr/bin/env node
// Clones the pinned upstream commit into ./upstream (git-ignored). Ask the user before the first run on a machine.
import { execFileSync } from 'node:child_process';
import { existsSync, mkdirSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const REPO = 'https://github.com/alchaincyf/huashu-art-motion.git';
const COMMIT = '9febcecee7e146cc2785beead188a5ae0e21eb65';
const dir = join(dirname(fileURLToPath(import.meta.url)), '..', 'upstream');
const git = (...a) => execFileSync('git', a, { stdio: 'inherit' });

if (!existsSync(join(dir, '.git'))) {
  mkdirSync(dir, { recursive: true });
  git('init', '-q', dir);
  git('-C', dir, 'remote', 'add', 'origin', REPO);
}
git('-C', dir, 'fetch', '-q', '--depth', '1', 'origin', COMMIT);
git('-C', dir, 'checkout', '-q', '--detach', COMMIT);
console.log(`huashu-art-motion: upstream at ${COMMIT.slice(0, 8)} in ${dir}`);
