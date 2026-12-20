# Source: remocn (trial)

- Upstream: https://github.com/Remocn/remocn (site: https://remocn.dev)
- Commit: `7a7e03f67858f1959d5d404eada792ccca212bd1` (pinned 2026-12-16)
- Licence: MIT (see `LICENSE` in this folder).
- Found through an Instagram reel (@_post2all, "5 Claude skills") the owner shared on 2026-12-15. Listed on Remotion's own resources page.

## What was taken (8 of about 790 registry items)

| Upstream `registry/remocn/` | Here | Change |
| --- | --- | --- |
| `whip-pan`, `zoom-blur`, `focus-pull`, `push-through`, `light-leak` | `transitions/*.tsx` | import paths only |
| `iris-wipe` | `transitions/iris-wipe.tsx` | import paths, plus one fix (marked `NDCH fix`): upstream paints the iris colour from progress 0, which covered the previous scene with a flat slab while the next one faded in. Found rendering `RemocnDemo`. |
| `glide`, `frame-rate` | `lib/*.ts` | unchanged (helpers the transitions import) |

NDCH settings (length, colours, light-leak strength) live in `ndch.ts`, not in the vendored files.

## What was left out, and why

- **The other ~780 items**: mostly SaaS promo scenes, UI mockups, charts and caption styles. The hub has its own caption law and the code-3d / shotcraft skills for inserts.
- **`ember-burn`, `paper-tear` and the other canvas transitions**: they draw through Chrome's experimental HTML-in-canvas API (`drawElementImage`), so they are not reliable in a headless render. Revisit when Remotion supports it by default.
- **`smoke-dissolve`, `grain-dissolve`, `perlin-dissolve`, `warp-dissolve`**: need `@paper-design/shaders-react` (WebGL). A good second step for REALMS if this trial is kept: one more dependency, then test a headless render.
- **The shadcn CLI install route** (`npx shadcn add @remocn/...`): needs Tailwind and a components.json; copying the files is smaller and pinned.

## Review at pin time (2026-12-16)

All eight vendored files were read and scanned for network calls, `eval`, storage and environment access: none. They are React components that set CSS on the scenes they wrap; `glide` also adjusts text rotation in the DOM after each frame to stop text stepping pixel by pixel.
`npx tsc --noEmit` passes, and `RemocnDemo` renders (228 frames, 1080x1920) with every transition checked on stills.
