#!/usr/bin/env node
// Graphify trial: PreToolUse / SessionStart hook wrapper.
// Passes the hook payload to `graphify hook-guard <mode>` only when Graphify is
// installed AND a graph has been built (graphify-out/graph.json). Otherwise it
// exits 0 silently, so sessions without Graphify (Claude Duet, fresh cloud
// clones, Windows without Python) never see hook errors.
// The guard is advisory: it adds a short "the graph already has..." note and
// never blocks a tool call. See .claude/graphify/README.md.
import { spawnSync } from "node:child_process";
import { existsSync, readFileSync } from "node:fs";
import { join } from "node:path";

const mode = process.argv[2];
if (!["search", "read", "compact"].includes(mode)) process.exit(0);

const root = process.env.CLAUDE_PROJECT_DIR || process.cwd();
if (!existsSync(join(root, "graphify-out", "graph.json"))) process.exit(0);

let input = "";
try {
  input = readFileSync(0, "utf8");
} catch {
  process.exit(0);
}

const res = spawnSync("graphify", ["hook-guard", mode], {
  input,
  cwd: root,
  encoding: "utf8",
  timeout: 8000,
  shell: process.platform === "win32",
  env: { ...process.env, GRAPHIFY_NO_TIPS: "1", GRAPHIFY_NO_CTA: "1" },
});

// Not installed, timed out or failed: stay silent and let the tool run.
if (res.error || res.status !== 0) process.exit(0);
if (res.stdout) process.stdout.write(res.stdout);
process.exit(0);
