# House ads: two sample character ads for invented brands
Code-only Blender (bpy 5.3.1), stop-motion at 12 poses a second, free render farm, synthesised sound. No paid generation.

| Ad | Character | Film | Performance | Sound |
|---|---|---|---|---|
| Harrow Pack Co, 20 s | `bag.py` (the zipper is the mouth) | `mara.py` | `mara_act.py`, `mara_times.py` | `snd2.py mara` |
| Small Menace Hot Sauce, 15.5 s | `peppr.py` | `peppr.py` | `pip_act.py`, `pip_times.py` | `snd2.py pip` |

1. Frames: change `farm.json` on a `claude/house-*` branch; the workflow returns them as artifacts.
2. Voice: Chatterbox (MIT) takes, processed by `mkvo.py`, which also writes `vo/lips_*.json`.
3. Finish: `snd2.py`, `master.sh` (-14 LUFS), then `comp2.py` (grade, captions, AI label on every frame, end card). `six.py` makes the 6 second cut.

BOONE (Gantry Cold Brew) lives in `spec-ads/BOONE` on `claude/boone-render`.
Every frame carries "AI-generated. No human performer is depicted."
