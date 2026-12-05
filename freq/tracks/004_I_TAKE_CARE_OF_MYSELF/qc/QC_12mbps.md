# FREQ 004 12 Mbps re-encode QC (Dec 5, 2026)

Each file is the 12 Mbps video remuxed with the audio stream copied from the QC'd 16–20 Mbps files. SSIM is measured after a sigma-2 blur on both, because film grain makes raw SSIM read low. Seam = mean absolute difference (0–255) between first and last frame on the looping reels.

| Cut | Size (before) | Video | Frames | Duration (s) | Audio | Loudness | SSIM vs QC'd | Loop seam |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| youtube  |  348 MB (was 469 MB)  | h264 High 1920 1080 30/1 12027219 6756 | same as before: 6756 | 225.216000 (before 225.216000) |  audio identical  |   I: -14.0 LUFS  Peak: -3.1 dBFS   | SSIM vs QC'd 0.981070 |   |
| vertical  |  347 MB (was 469 MB)  | h264 High 1080 1920 30/1 12023406 6756 | same as before: 6756 | 225.216000 (before 225.216000) |  audio identical  |   I: -14.0 LUFS  Peak: -3.1 dBFS   | SSIM vs QC'd 0.984080 |   |
| cut3m  |  268 MB (was 442 MB)  | h264 High 1080 1920 30/1 12049710 5200 | same as before: 5200 | 173.333333 (before 173.333333) |  audio identical  |   I: -14.0 LUFS  Peak: -2.4 dBFS   | SSIM vs QC'd 0.984339 |  seam 2.4 |
| short  |  90 MB (was 148 MB)  | h264 High 1080 1920 30/1 12163825 1733 | same as before: 1733 | 57.773000 (before 57.773000) |  audio identical  |   I: -13.9 LUFS  Peak: -4.0 dBFS   | SSIM vs QC'd 0.984543 |  seam 2.0 |
| hook  |  30 MB (was 50 MB)  | h264 High 1080 1920 30/1 12387788 578 | same as before: 578 | 19.266667 (before 19.266667) |  audio identical  |   I: -14.0 LUFS  Peak: -4.5 dBFS   | SSIM vs QC'd 0.984023 |  seam 2.3 |
