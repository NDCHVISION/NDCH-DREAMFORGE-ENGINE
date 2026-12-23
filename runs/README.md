# Run records

One JSON per piece that takes more than one session, so Claude, Duet, Dot, Codex or anyone else can pick it up without asking the owner what happened. Name it by the posted number and title (`038_TITLE.json`).

```bash
npm run record -- new 038_TITLE --by Claude --goal "What this piece has to do"
npm run record -- show 038_TITLE
npm run record -- act 038_TITLE youtube:post submitted --by Claude
npm run record -- act 038_TITLE youtube:post confirmed --by Claude --ref https://youtu.be/...
```

Edit the lists by hand: `confirmed` (fact and proof), `rejected` (idea and why, so nobody tries it again), `next`, `unverified`. `npm test` checks every record.

**Outside actions** are anything a retry could double: a post, an upload, a scheduled slot, a paid render.

| State | Means | Next |
| --- | --- | --- |
| `planned` | not sent | log `submitted`, then press the button |
| `submitted` | sent, no answer yet | look, then `confirmed` or `absent` |
| `unknown` | it failed or timed out and may have gone through | look on the platform first |
| `confirmed` | seen on the platform, with its link in `ref` | done, never send again |
| `absent` | someone looked and it is not there | safe to send again |

It only protects actions that get logged, and two agents on two branches can't see each other's log, so still check the platform.

This repo is public: no keys, no B line, nothing about the owner's medical identity. Rules still go in `DIRECTION.md`; this is the state of one piece, not a rulebook.
