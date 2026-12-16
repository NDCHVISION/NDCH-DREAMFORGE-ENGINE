# cpp-3d-styles: first test (2026-12-15)

Rendered in the cloud workspace (2 CPU cores, no GPU) from the pinned upstream, untouched studies, to prove the engine and measure vertical framing before any reel uses it.

| Test | Command | Time | Output |
| --- | --- | --- | --- |
| Full vertical clip, #7 forge ("Two Blows") | `render_style.py 7 renders/cpp-3d/ndch_forge_two_blows_vertical_test.mp4` | 4 min 57 s (2 workers) | 1080x1920, 24 fps, 6.0 s, 144 frames, H.264 CRF 16 (~28 Mbps), silent |
| One vertical still of each of the other 15 shortlist styles | `render_style.py <id> ... --snap <poster frame>` | 1 to 15 s each, compile included | `shortlist_vertical_snaps.jpg` in this folder |

Upstream fetch (sparse, skill folder only): 3 s, 86 MB.

## What worked

- Every shortlist style compiled and rendered first time with the stock toolchain (clang++, ffmpeg). No packages, no network after the fetch.
- Native vertical works: the renderer takes any width and height, so 1080x1920 is drawn, not cropped. No upscale softness.
- The forge reads as NDCH straight away: iron, fire, scale and sparks, grounded and heavy. Second-blow sparks land inside the safe area.
- Speed is practical: about 4 s a frame at 1080x1920 on one core, so a 6 s shot is about 5 minutes on two.

## Fix before a reel uses them

1. **Hooks start late.** The forge's first blow lands around 1.5 s. For a first-second hook, take `--start 30` so the strike lands immediately (DIRECTION rule 35: "damn" in the first seconds, first frame already in motion).
2. **Portrait tightens the frame.** The vertical field of view is kept, so the frame tightens and the top of the hammer leaves the frame. Fine for a hook; for a wide establishing beat, widen the field of view in the study's camera.
3. **Some sets end in portrait.** #569 (the sea runs out in the bottom third), #12 (the sky dome's edge at the top) and #567 (the ground's edge at the bottom) were built for 16:9. Extend the set or re-aim the camera in C++ before use. Marked "fix camera" in `SHORTLIST.md`.
4. **Small subjects drift in portrait.** #507, #536, #564 and #78 leave the product small in a tall black frame. Push the camera in. Marked "push in".
5. **Palette.** The studies keep upstream colour. For brand use, pull highlights toward gold `#C9A24A` and cream `#F5F2EB` in the study's shading where the style allows (the forge already sits there).
6. **Silent and unbranded.** Each shot needs the reel's audio, a fitted transition, and the flat NDCH mark when it stands alone. It goes through `gemini-review` in context before a PR.

## Not done yet

No adapted shot (a new subject, NDCH palette, retimed C++) has been made from a study. The first real use is a hook or insert for an upcoming reel, chosen by the owner, which will prove the adapt step end to end.
