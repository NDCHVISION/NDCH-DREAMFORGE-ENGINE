#!/usr/bin/env node
// Graphify trial: SessionStart (startup/resume) hook for CLOUD sessions only.
// Cloud sessions start from a fresh clone, so graphify-out/ (git-ignored) is
// missing. This installs the pinned Graphify if needed and builds the code-only
// graph in a DETACHED background process, so the session never waits on it.
// Until the graph exists, graphify-guard.mjs stays silent; once it lands
// (about 30 s), the search hints switch on by themselves.
// Local sessions (the owner's PC) are left alone: there the owner runs
// `npm run graph` after big pulls. See .claude/graphify/NDCH_RULES.md.
import { spawn } from "node:child_process";
import { existsSync, mkdirSync, openSync } from "node:fs";
import { join } from "node:path";

if (process.env.CLAUDE_CODE_REMOTE !== "true") process.exit(0);

const root = process.env.CLAUDE_PROJECT_DIR || process.cwd();
if (existsSync(join(root, "graphify-out", "graph.json"))) process.exit(0);

const PIN = "graphifyy==0.9.129";
const script = [
  "set -u",
  // Prefer uv (own Python 3.13, puts graphify on ~/.local/bin); fall back to pip.
  `command -v graphify >/dev/null 2>&1 || { command -v uv >/dev/null 2>&1 && uv tool install -q ${PIN} --python 3.13; } || python3 -m pip install -q --user ${PIN} || python3 -m pip install -q --break-system-packages ${PIN}`,
  'export PATH="$HOME/.local/bin:$PATH" GRAPHIFY_NO_TIPS=1 GRAPHIFY_NO_CTA=1',
  "graphify update .",
].join("\n");

try {
  mkdirSync(join(root, "graphify-out"), { recursive: true });
  const log = openSync(join(root, "graphify-out", "session-build.log"), "a");
  const child = spawn("bash", ["-c", script], {
    cwd: root,
    detached: true,
    stdio: ["ignore", log, log],
  });
  child.unref();
} catch {
  // Never block or fail a session over the graph.
}
process.exit(0);
