# Video skills: Remotion motion graphics and Paint MV

Two Claude Code skills live in `.claude/skills/`. Sessions working in this repo load them automatically.
How NDCH plans to use them: [VIDEO_SKILLS_PLAN.md](VIDEO_SKILLS_PLAN.md).

| Skill | What it is | Source (licence) | Use it for |
|---|---|---|---|
| `remotion-motion-graphics` | Motion-design rules and a component library for Remotion (React video) | haidrrrry/claude-remotion-skill @ `1dcbe5e` (MIT) | Cards and graphics in `remotion/`: titles, kinetic type, FREQ lyric layers, Shorts graphics |
| `paint-mv` (+ `-storyboard`, `-animate`, `-render`) | Song + lyrics to a watercolour-and-ink music video, painted with p5.brush | lintsinghua/paint-mv-skills @ `ca8f5f7` (MIT); engine from JohnHeibel/PDoomVideo (**no licence**) | A painted MV for a FREQ or REALMS song, on an explicit ask only |

Each skill folder has `SOURCE.md` (where it came from, what changed) and `NDCH_RULES.md` (read first; overrides upstream).

## What each would install or run

Nothing below has been installed or run. Each needs the user's yes first.

**Remotion** (`remotion/`, its own `package.json`, separate from the root and from CI):
- `npm install`: remotion, @remotion/cli, @remotion/google-fonts, react, react-dom, typescript, @types/react.
- First render downloads Chrome Headless Shell. Google font files are fetched at render time.
- Then `npm run still` / `npm run render` write to `remotion/out/` (git-ignored).

**Paint MV:**
- `fetch_upstream.mjs`: `git clone` of PDoomVideo, `patch`, copies its engine and examples into the skill folders (git-ignored).
- `new_project.mjs`: runs the above, then `npm ci` for p5, p5.brush and puppeteer-core in the new project.
- Machine needs Node 18+, ffmpeg, Google Chrome, git, patch.
- `align_lyrics.py` (untimed lyrics only): `uv` installs faster-whisper and downloads a 0.5 to 3 GB model. FREQ doesn't need it.

## Repo wiring

- `.claude/**` and `remotion/out/**` are ignored by ESLint; `remotion/` is outside the root `tsconfig.json`.
  `remotion/` has its own `tsconfig.json` and `npm run typecheck`.
- `.gitignore` keeps PDoomVideo's fetched files and Remotion renders out of git.
- The existing ffmpeg pipelines (`express-build`, `freq-video`, `freq-qc`) are unchanged.
