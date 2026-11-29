# Source

- Upstream: https://github.com/lintsinghua/paint-mv-skills
- Commit: `ca8f5f75f186d590e687542b106aa73ceff9133c` (copied 2026-11-29)
- Licence: MIT (see `LICENSE` in this folder). Covers `paint-mv`, `paint-mv-storyboard`, `paint-mv-animate`, `paint-mv-render`.
- Copied verbatim except the `description` in `paint-mv/SKILL.md` (scoped to explicit asks) and one pointer line.
  Added `NDCH_RULES.md` and this file. Not copied: demo media and the upstream `.claude` / `.cursor` symlinks.

## Licence gap: the engine is not MIT

The painting engine is not in this repo. `paint-mv/scripts/fetch_upstream.mjs` clones
https://github.com/JohnHeibel/PDoomVideo at `dff37f6b154e21dc21d9f27509debb059c5e0206` and copies its
`render.mjs`, `studio.html` and `src/{core,timeline,props,clawd,cast}.js` into `paint-mv/template/`, its nine
chapters into `paint-mv-animate/examples/` and its storyboard into `paint-mv-storyboard/pdoom-storyboard.md`.

PDoomVideo has **no licence file** (checked 2026-11-29), so by default all rights are reserved by its author.
`template.patch` here is a diff against that code and quotes some of it as context.

- Those fetched paths are git-ignored. Never commit them.
- Ask the user before running `fetch_upstream.mjs` or `new_project.mjs` (which calls it).
- Don't publish or monetize a video rendered with this engine until the licence question is settled
  (ask the PDoomVideo author, or replace the engine).
