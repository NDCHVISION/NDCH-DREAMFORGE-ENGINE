# PULLED BACK: pose-guided slides

Chosen Dec 14, 2026 over the backlit-silhouette and hybrid fixes, after the Dec 9 Qwen picks failed on hands, string and arrow.

**Method.** `pose_plates.py` draws a clay mannequin to real archery form (bow arm straight, three-finger hook, anchor under the jaw with the string on the nose, drawing elbow in line with the arrow, string in a V to the nock). Qwen-Image-Edit-2509 on the free lane (`image-edit` engine, `free-gen/pulled-back-pose` branch) turns the plate photoreal while keeping the pose. Then a second edit swaps in the brief's world (basalt ridge, gold veins, chasm, storm dusk) and leaves the archer alone. Output is 864x1248, so slides need an upscale before release.

| Slide | Status | File |
| --- | --- | --- |
| 01 PULL | **Pick v3 (Dec 16)**: v2 (veins thinned) edited in ChatGPT (NDCH_SYMBOLS_REALITY, chat "Resolve Conflicting Image Briefs") with 02 as the face reference: head turned to side profile facing right, looking down the arrow, string on the face, hand anchored under the near-side jaw (three-under), same man as 02/03, ring removed. Owner flagged v2's head facing the camera. Free FLUX Kontext could not make this turn (7/7b/7c). | `pick_01_pull_v3.png` |
| 02 HOLD | **Pick v2 (Dec 15)**: v1 (ChatGPT hand fix composited onto the original through `mask_02_hand_final.png`, face kept) cleaned by `bead_02_cleanup.py`: stray second string under the fingers removed; the over-done water drops on head and face toned down to a light rain sheen (owner: they read as makeup), haircut texture kept. | `pick_02_hold_v2.png` |
| 03 AIM | **Pick v2 (Dec 15)**. v1 (`pick_03_aim_v1.png`, ChatGPT chat "Cinematic Archer Photograph") was rejected by the owner: the drawing hand cupped the back of his neck under the ear, so he was "shooting from behind his head". From behind with the head turned to the target, the hand anchors on the FAR side of the jaw, hidden by the head, with only the fingertips showing at the front of the chin. `hand_03_plate.py` painted that as clay (`plate_03_hand.png`); ChatGPT rendered it. Lesson: on any view from behind, check which side of the head the drawing hand is on. | `pick_03_aim_v2.png` |
| 04 RELEASE | **Cut v2 (Dec 16)**: Wan reroll take 2 (release `free-pulled-back-pose-8b`) from `pick_01_pull_v3.png`, same approved prompt, trimmed to 3.0 s: head on the target throughout, arrow slides out through the bow (frames 30-33), string snaps straight, fingers open along the jaw. Round 8 take 1 was rejected (arrow stub left on his collar); takes 2-3 had no clean release or turned the head to camera. 560x832, upscale at assembly. Replaces cut v1 (from 01 v1, head toward camera). | `PULLED_BACK_04_RELEASE_cut_v2.mp4` |
| 05 MARK | Disc plates from Dec 9 (`free-pulled-back-qwen-3`), with the arrow composited in code. | |

Free-lane releases: `free-pulled-back-pose-1`, `-2`, `-3` (results.json in each).

**Dec 22: bowstring fix.** The reel now uses `pick_01_pull_v4.png` (from v3) and `pick_03_aim_v3.png` (from v2): the string runs in front of his face to his fingers and the arrow is nocked on it. Made by `../reel/strings.py`.

**Dec 22, later: the true draw.** Current picks: `pick_01_pull_v5.png` (the draw redrawn by Gemini, `01_draw_gemini.png`), `pick_03_aim_v4.png` and `pick_05_mark_v2.png` (turned, so everything runs left to right).

**Dec 22, v7: current picks.** `pick_01_pull_v6.png`, `pick_02_hold_v3.png`, `pick_03_aim_v5.png`, `pick_05_mark_v3.png`, built by `../reel/arrow_fix.py` from the cleared pictures `clean_01/02/03/05.png`.
