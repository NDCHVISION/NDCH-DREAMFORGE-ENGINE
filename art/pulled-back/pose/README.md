# PULLED BACK: pose-guided slides

Chosen Dec 14, 2026 over the backlit-silhouette and hybrid fixes, after the Dec 9 Qwen picks failed on hands, string and arrow.

**Method.** `pose_plates.py` draws a clay mannequin to real archery form (bow arm straight, three-finger hook, anchor under the jaw with the string on the nose, drawing elbow in line with the arrow, string in a V to the nock). Qwen-Image-Edit-2509 on the free lane (`image-edit` engine, `free-gen/pulled-back-pose` branch) turns the plate photoreal while keeping the pose. Then a second edit swaps in the brief's world (basalt ridge, gold veins, chasm, storm dusk) and leaves the archer alone. Output is 864x1248, so slides need an upscale before release.

| Slide | Status | File |
| --- | --- | --- |
| 01 PULL | **Pick v1** (round 3). The form reads right: the hand is at the jaw, the string runs to the fingers, and the arrow sits on the bow hand. The gold veins are too thick and lava-like and need thinning. | `pick_01_pull_v1.png` |
| 02 HOLD | Candidate only. The face and light are right, but the hand pinches the arrow when it should hook the string with three fingers. Next: a code mask over the hand and a hand-only edit. | `cand_02_hold_v1.png` |
| 03 AIM | Not run. The over-the-shoulder plate is too ambiguous in 2D; plan to edit from the 01 pick. | `plate_03_aim.png` |
| 04 RELEASE | Failed twice: the model won't let go of the string, so the hand stays at the face. Next: make 04 a Wan image-to-video release from the 01 pick (the brief already plans 04 as a full shot). | `plate_04_release.png` |
| 05 MARK | Disc plates from Dec 9 (`free-pulled-back-qwen-3`), with the arrow composited in code. | |

Free-lane releases: `free-pulled-back-pose-1`, `-2`, `-3` (results.json in each).
