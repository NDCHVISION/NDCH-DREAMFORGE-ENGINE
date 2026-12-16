#!/usr/bin/env node
// Clones only the skill folder of the pinned upstream commit into ./upstream (git-ignored), about 55 MB.
// Ask the user before the first run on a machine. The films, viewer and 1.1 GB offline library are never fetched.
import { execFileSync } from 'node:child_process';
import { existsSync, mkdirSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const REPO = 'https://github.com/petergpt/cpp-3d-styles.git';
const COMMIT = '839fc738a85513fc7bd14fb36076029e3d6ac89f';
const dir = join(dirname(fileURLToPath(import.meta.url)), '..', 'upstream');
const git = (...a) => execFileSync('git', a, { stdio: 'inherit', env: { ...process.env, GIT_LFS_SKIP_SMUDGE: '1' } });

if (!existsSync(join(dir, '.git'))) {
  mkdirSync(dir, { recursive: true });
  git('init', '-q', dir);
  git('-C', dir, 'remote', 'add', 'origin', REPO);
  git('-C', dir, 'sparse-checkout', 'set', 'skills/code-to-video-cpp', 'LICENSE');
}
git('-C', dir, 'fetch', '-q', '--depth', '1', '--filter=blob:none', 'origin', COMMIT);
git('-C', dir, 'checkout', '-q', '--detach', COMMIT);
console.log(`cpp-3d-styles: upstream at ${COMMIT.slice(0, 8)} in ${dir}`);
