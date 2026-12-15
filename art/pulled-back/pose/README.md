# PULLED BACK: pose-guided slides

Chosen Dec 14, 2026 over the backlit-silhouette and hybrid fixes, after the Dec 9 Qwen picks failed on hands, string and arrow.

**Method.** `pose_plates.py` draws a clay mannequin to real archery form (bow arm straight, three-finger hook, anchor under the jaw with the string on the nose, drawing elbow in line with the arrow, string in a V to the nock). Qwen-Image-Edit-2509 on the free lane (`image-edit` engine, `free-gen/pulled-back-pose` branch) turns the plate photoreal while keeping the pose. Then a second edit swaps in the brief's world (basalt ridge, gold veins, chasm, storm dusk) and leaves the archer alone. Output is 864x1248, so slides need an upscale before release.

| Slide | Status | File |
| --- | --- | --- |
| 01 PULL | **Pick v1** (round 3). The form reads right: the hand is at the jaw, the string runs to the fingers, and the arrow sits on the bow hand. The gold veins are too thick and lava-like and need thinning. | `pick_01_pull_v1.png` |
| 02 HOLD | **Pick v2 (Dec 15)**: v1 (ChatGPT hand fix composited onto the original through `mask_02_hand_final.png`, face kept) cleaned by `bead_02_cleanup.py`: stray second string under the fingers removed; the over-done water drops on head and face toned down to a light rain sheen (owner: they read as makeup), haircut texture kept. | `pick_02_hold_v2.png` |
| 03 AIM | **Pick v1 (Dec 15)**: made in ChatGPT (NDCH_SYMBOLS_REALITY, chat "Cinematic Archer Photograph", https://chatgpt.com/g/g-p-6aa477142b6081918265aeab4c596c46-ndch-symbols-reality/c/6b20de3a-1524-83e9-af27-66b83239ec22) from the 01 pick, in three steps: softer fine-art wording (back of the archer, the shaft leading the eye to the disc) got past the filter that blocked it Dec 14; a corrective edit fixed the archery (string V to the hooked fingers at the jaw, bow bent, arrow on the bow hand); a last edit moved the sun-disc onto the arrow's line. The free Qwen edit Space still throws RuntimeError (Dec 15). 1024x1536. | `pick_03_aim_v1.png` |
| 04 RELEASE | **Approved: cut v1 (Dec 14)**: Wan take 1 from the 01 pick, trimmed to 2.75 s (hold, fingers open, string snaps, arrow streaks out in frames 34-37, hand back past the ear). All three takes twist the bow sideways after about 2.8 s, so that tail is cut. Cut: `PULLED_BACK_04_RELEASE_cut_v1.mp4` (576x832, upscale at assembly); raw takes 1-3 on release `free-pulled-back-pose-5`. Prompt: `wan_04_release.md`. Earlier, failed twice as a still: the model won't let go of the string, so the hand stays at the face. Next: make 04 a Wan image-to-video release from the 01 pick (the brief already plans 04 as a full shot). | `plate_04_release.png` |
| 05 MARK | Disc plates from Dec 9 (`free-pulled-back-qwen-3`), with the arrow composited in code. | |

Free-lane releases: `free-pulled-back-pose-1`, `-2`, `-3` (results.json in each).
