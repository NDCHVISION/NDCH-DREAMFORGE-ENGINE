# nano-video trial

**Question:** does the skill make coded shots cheaper with no loss in quality?

**Decision rule, set before the comparison:** keep it only if, on the same brief, it uses at least 25% less usage than a normal session and Gemini scores its shot no more than 0.3 lower. Otherwise delete the skill.

## Fair test

Two fresh sessions, same model, same brief, neither told about the other: A without the skill, B with it. Log both, then send both files to Gemini without saying which is which. One pair is a hint; do three before calling it.

- [ ] Pair 1
- [ ] Pair 2
- [ ] Pair 3
- [ ] Decision

| Pair | Shot | Side | Usage | Turns with a render | Lines | Gemini | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- |

## First shot: does it work at all? (2026-12-23)

`eclipse/`: totality crossing a salt desert, the world of MOTICLIPS 007 STILL BURNING. C++, 6 s, 1080x1920, 30 fps, silent, no paid generation.

Not a side of the test: it was made in the session that set the skill up, with no usage logged and no version without the skill to compare. It is a look test, not an approved shot for 007. Gemini has not seen it.

```bash
bash docs/nano-video/eclipse/render.sh     # to renders/nano-video/, a minute or two on two cores
```

What it taught, now in the skill: the first sheet was washed out and the salt ridges too thick, and one edit fixed both. The full-size frame then showed blocky grain that the small sheet had hidden, so a full-size look is now a step.
