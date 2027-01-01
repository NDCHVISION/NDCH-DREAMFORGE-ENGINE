# raea trial

[raea](https://github.com/shinyobjectz/raea) ("Render Anything") draws a coded scene (TypeScript, Three.js) straight to video, 2D, 3D and sound in one file, without a browser. The owner shared it from an Instagram post by 0xsojalsec on 2026-12-31. The post shows 0.2.0 and React; 0.3, out on Dec 29, is a rewrite on Solid and Three.js that cannot open 0.2 projects.

**Question:** can it make a MECHANICA shot that stands beside the Blender one, for less?

**Decision rule, set before the shot was made:** keep it only if the shot looks better in Gemini, both orders (DIRECTION.md rule 45), or clearly uses less Claude usage. Otherwise delete this folder and the row in `ANIMATION_SKILLS.md`.

- [x] Shot made (2026-12-31)
- [ ] Gemini, both orders. Tried twice on 2026-12-31 in the NDCH work account (Roman Banks was signed out): Neon answered "I'm having a hard time fulfilling your request" both times. Waiting on the owner's run.
- [ ] Usage. Not measured: this was a port of a finished film, so it says nothing about the cost of a new one.
- [ ] Decision

## The shot

THE MARGIN, film frames 0 to 149 (5 s): the knife takes the strip, he falls with it, then gets up. Same sizes, timing, camera, spider rig, page, caption and score as `margin.py` (branch `claude/mechanica-art-2027`); the engraving is a port of `ll.py`.

```bash
bash docs/raea/margin-cut/render.sh     # renders/raea/margin_cut_raea.mp4; pinned to 0.3.1 and checksum-checked
```

![Blender left, raea right](margin-cut/blender_left_raea_right.jpg)

| | Blender (the film's own route) | raea 0.3.1 |
| --- | --- | --- |
| Time a frame, 1080x1920, two CPU cores, no GPU | about 25 s (3 samples, denoised; the film itself uses more) | about 2.2 s |
| The 150 frames | about 1 hour at that rate | 5 min 40 s |
| File | | H.264 1080x1920, 20.5 Mbps, -14.1 LUFS, -3.6 dB peak |

The Blender side of the comparison was rendered at 720x1280 to save time, so judge it at preview size. The speed is the CPU's: no GPU was tested.

## What it taught

Claude's own eye, not a review score:

- **The original still looks better.** Bolder outlines, richer shadows under the paper, a stronger caption edge.
- **raea wins one thing:** his legs lie on top of the paper. In the original they sink into it during the cut (about frames 20 to 66). Worth fixing in the film, with `pickup-lane`, before Jan 22.
- **No soft contact shading** in its normal mode. The shadow under him is painted in by hand. Ray tracing gives real light, but does not take custom materials, so the engraving cannot use it.
- **Thin cuts break into dots** where the light fades out.
- **Colours from a custom material are already screen colours.** Converting them again turned everything dark.
- **The scene is built in a temporary folder.** Read files beside it from the working directory, not from the scene's own address.
- `raea check` is useful: it caught a caption that gives too little reading time, a wrong font name, and words sitting under the apps' buttons.

## Guardrails

- Licence FSL-1.1: free to use for our videos; not to sell a tool that competes with it. Each version becomes Apache 2.0 after two years.
- Pin the version. It changes daily.
- Leave `raea research` off: it studies other accounts' posts, and the hub allows no scrapers.
- `render.sh` gives it no network and does not install its agent skills.
