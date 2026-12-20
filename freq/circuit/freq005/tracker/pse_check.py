#!/usr/bin/env python3
"""Photosensitive flash check for a finished video (a Harding-style screen, not a certified test).

    python3 pse_check.py video.mp4 [--from S] [--to S]

Decodes the picture small and greyscale, converts to relative luminance (linear light), and for the whole frame and
each quarter of it (a flash over a quarter of the screen counts) finds luminance transitions: a rise or fall of at least
0.10 where the darker side is below 0.80. Two opposing transitions make one flash. More than 3 flashes inside any
1-second window fails. Exit 0 = pass, 1 = fail; prints the worst windows.
"""
import subprocess, sys, argparse
import numpy as np

ap = argparse.ArgumentParser(); ap.add_argument('video'); ap.add_argument('--from', dest='a', type=float, default=0); ap.add_argument('--to', dest='b', type=float)
a = ap.parse_args()
W, H = 48, 84
probe = subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=r_frame_rate,width,height', '-of', 'csv=p=0', a.video]).decode().strip().split(',')
w0, h0, fr = int(probe[0]), int(probe[1]), probe[2]
fps = eval(fr)
if w0 > h0: W, H = 84, 48
cmd = ['ffmpeg', '-v', 'error', '-ss', str(a.a)] + (['-to', str(a.b)] if a.b else []) + ['-i', a.video, '-vf', f'scale={W}:{H}:flags=area,format=gray', '-f', 'rawvideo', '-']
raw = subprocess.run(cmd, capture_output=True).stdout
fr_ = np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.float32) / 255
lin = np.where(fr_ <= 0.04045, fr_ / 12.92, ((fr_ + 0.055) / 1.055) ** 2.4)
regions = {'frame': lin.mean((1, 2)), 'top-left': lin[:, :H // 2, :W // 2].mean((1, 2)), 'top-right': lin[:, :H // 2, W // 2:].mean((1, 2)),
           'bottom-left': lin[:, H // 2:, :W // 2].mean((1, 2)), 'bottom-right': lin[:, H // 2:, W // 2:].mean((1, 2))}
worst, fails = (0, None, None), []
for name, L in regions.items():
    # transitions: walk the signal keeping the last extreme; a swing of >= 0.10 (darker side < 0.8) is a transition
    trans = []; ext = L[0]; direction = 0
    for i in range(1, len(L)):
        d = L[i] - ext
        if direction >= 0 and L[i] > ext: ext = L[i]
        if direction <= 0 and L[i] < ext: ext = L[i]
        if abs(L[i] - ext) >= 0.10 and min(L[i], ext) < 0.80:
            nd = 1 if L[i] > ext else -1
            if nd != direction: trans.append(i); direction = nd
            ext = L[i]
    trans = np.array(trans)
    win = int(round(fps))
    for i in range(len(trans)):
        n = np.sum((trans >= trans[i]) & (trans < trans[i] + win))
        flashes = n // 2
        if flashes > worst[0]: worst = (flashes, name, a.a + trans[i] / fps)
        if flashes > 3: fails.append((name, round(a.a + trans[i] / fps, 2), int(flashes)))
# NDCH house rule, stricter than Harding: no "pops". A pop is a jump of 20+ grey levels (gamma 0-255) in the whole
# frame or any quarter that comes back within 3 frames: an impact frame or strobe. Real cuts do not come back.
g8 = fr_ * 255
gr = {'frame': g8.mean((1, 2)), 'top-left': g8[:, :H // 2, :W // 2].mean((1, 2)), 'top-right': g8[:, :H // 2, W // 2:].mean((1, 2)),
      'bottom-left': g8[:, H // 2:, :W // 2].mean((1, 2)), 'bottom-right': g8[:, H // 2:, W // 2:].mean((1, 2))}
pops = []
for name, m in gr.items():
    for i in range(1, len(m) - 1):
        if abs(m[i] - m[i - 1]) >= 20 and any(abs(m[min(len(m) - 1, i + k)] - m[i - 1]) < 8 for k in (1, 2, 3)):
            pops.append((name, round(a.a + i / fps, 2)))
if pops:
    ts = sorted({p[1] for p in pops}); print(f'POPS: {len(ts)} single-frame flashes, first at', ts[:12]); fails.append(('pops', ts[0], len(ts)))
print(f'{len(lin)} frames at {fps:.2f} fps; worst: {worst[0]} flashes in 1 s ({worst[1]}, at {worst[2] if worst[2] is None else round(worst[2], 2)} s)')
if fails:
    seen = set();
    for f in fails:
        k = (f[0], int(f[1]))
        if k in seen: continue
        seen.add(k); print('FAIL', f)
    sys.exit(1)
print('PASS: no more than 3 flashes in any second, whole frame or any quarter')
