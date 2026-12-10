#!/usr/bin/env node
// Clones the pinned upstream commit into ./upstream (git-ignored). Ask the user before the first run on a machine.
// Never run upstream's install.sh: it links every upstream skill into ~/.claude/skills. Use kit/setup.sh only (see NDCH_RULES.md).
import { execFileSync } from 'node:child_process';
import { existsSync, mkdirSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const REPO = 'https://github.com/artemnovitckii/claude-animation-skills.git';
const COMMIT = '53f914f7c694b4d4db707e34ebf9af5b3fc18814';
const dir = join(dirname(fileURLToPath(import.meta.url)), '..', 'upstream');
const git = (...a) => execFileSync('git', a, { stdio: 'inherit' });

if (!existsSync(join(dir, '.git'))) {
  mkdirSync(dir, { recursive: true });
  git('init', '-q', dir);
  git('-C', dir, 'remote', 'add', 'origin', REPO);
}
git('-C', dir, 'fetch', '-q', '--depth', '1', 'origin', COMMIT);
git('-C', dir, 'checkout', '-q', '--detach', COMMIT);
console.log(`code-3d-inserts: upstream at ${COMMIT.slice(0, 8)} in ${dir}`);
