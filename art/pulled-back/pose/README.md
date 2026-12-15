# PULLED BACK: pose-guided slides

Chosen Dec 14, 2026 over the backlit-silhouette and hybrid fixes, after the Dec 9 Qwen picks failed on hands, string and arrow.

**Method.** `pose_plates.py` draws a clay mannequin to real archery form (bow arm straight, three-finger hook, anchor under the jaw with the string on the nose, drawing elbow in line with the arrow, string in a V to the nock). Qwen-Image-Edit-2509 on the free lane (`image-edit` engine, `free-gen/pulled-back-pose` branch) turns the plate photoreal while keeping the pose. Then a second edit swaps in the brief's world (basalt ridge, gold veins, chasm, storm dusk) and leaves the archer alone. Output is 864x1248, so slides need an upscale before release.

| Slide | Status | File |
| --- | --- | --- |
| 01 PULL | **Pick v1** (round 3). The form reads right: the hand is at the jaw, the string runs to the fingers, and the arrow sits on the bow hand. The gold veins are too thick and lava-like and need thinning. | `pick_01_pull_v1.png` |
| 02 HOLD | **Hand fixed in ChatGPT (Dec 14)**, from `plate_02_hand.png` (a clay three-finger hook painted over the pinching hand by `hand_02_plate.py`). The free Qwen lanes were all down: the monthly Inference Providers credit is spent (402), the 2509 Space throws TypeError, and the Fast Space throws RuntimeError. Result lives in ChatGPT project NDCH_SYMBOLS_REALITY, chat "Edit archer hand image" (https://chatgpt.com/g/g-p-6aa477142b6081918265aeab4c596c46-ndch-symbols-reality/c/6b2096a8-3168-83ea-9f5f-cff724628e7a), 1044x1507. Pending: the downloaded file, then only the masked hand is composited onto `cand_02_hold_v1.png` so the face stays the original. | `cand_02_hold_v1.png`, `plate_02_hand.png`, `mask_02_hand.png` |
| 03 AIM | Blocked Dec 14: ChatGPT (chat "Archery Image Review") failed it twice, likely its filter on an over-the-shoulder aim; free Qwen lanes down for the day. Retry Dec 15: Qwen edit Space from `pick_01_pull_v1.png` once the ZeroGPU quota resets, else ChatGPT with softer wording. | `plate_03_aim.png` |
| 04 RELEASE | **Approved: cut v1 (Dec 14)**: Wan take 1 from the 01 pick, trimmed to 2.75 s (hold, fingers open, string snaps, arrow streaks out in frames 34-37, hand back past the ear). All three takes twist the bow sideways after about 2.8 s, so that tail is cut. Cut: `PULLED_BACK_04_RELEASE_cut_v1.mp4` (576x832, upscale at assembly); raw takes 1-3 on release `free-pulled-back-pose-5`. Prompt: `wan_04_release.md`. Earlier, failed twice as a still: the model won't let go of the string, so the hand stays at the face. Next: make 04 a Wan image-to-video release from the 01 pick (the brief already plans 04 as a full shot). | `plate_04_release.png` |
| 05 MARK | Disc plates from Dec 9 (`free-pulled-back-qwen-3`), with the arrow composited in code. | |

Free-lane releases: `free-pulled-back-pose-1`, `-2`, `-3` (results.json in each).
