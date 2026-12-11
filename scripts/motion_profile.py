"""Motion profile of a rendered reel: mean frame-to-frame change per second (0-255 scale, 270x480 grey).

Rule 35's gate in numbers. Run on every render before release:
    python3 scripts/motion_profile.py reel.mp4
It fails (exit 1) when the first second is calmer than the reel's own median second, which is how
RECALL S3 v1 shipped (first second 1.2 against peaks of 10 to 18), and it lists every stretch of
3+ seconds under 1.0, the dead spots to give a move, a light or a cut.
"""
import sys
import cv2
import numpy as np


def profile(path):
    c = cv2.VideoCapture(path); fps = c.get(cv2.CAP_PROP_FPS) or 30
    prev, d = None, []
    while True:
        ok, f = c.read()
        if not ok: break
        g = cv2.resize(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), (270, 480)).astype(np.float32)
        if prev is not None: d.append(float(np.abs(g - prev).mean()))
        prev = g
    n = int(round(fps))
    return [float(np.mean(d[i * n:(i + 1) * n])) for i in range(len(d) // n)]


if __name__ == '__main__':
    sec = profile(sys.argv[1])
    print('per second:', ' '.join(f'{x:.1f}' for x in sec))
    med = float(np.median(sec))
    dead, run = [], 0
    for i, x in enumerate(sec + [99]):
        if x < 1.0: run += 1
        else:
            if run >= 3: dead.append((i - run, i))
            run = 0
    print(f'first second {sec[0]:.1f}, median {med:.1f}, peak {max(sec):.1f}')
    for a, b in dead: print(f'dead spot {a}-{b} s')
    if sec[0] < med:
        print('FAIL: the opening is calmer than the reel (rule 35: frame one is the most striking image)'); sys.exit(1)
