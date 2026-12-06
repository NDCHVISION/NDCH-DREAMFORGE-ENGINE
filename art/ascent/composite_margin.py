"""v3: put the frame-sized 9:16 plate (1080x1920) back, pixel-exact, into its margin outpaint, giving a
1242x2208 plate with ~7.5% of extra world on every side for the camera to travel into.
Only the plate's outer 48 px are feathered into the outpaint, all four sides.
usage: python3 composite_margin.py plate.png margin_outpaint.png out.png"""
import sys, numpy as np, cv2
sys.path.insert(0, '.')
from composite import locate
PW, PH = 1242, 2208
plate = cv2.imread(sys.argv[1]); op = cv2.imread(sys.argv[2])
A, n = locate(plate, op)
s = float(np.sqrt(abs(np.linalg.det(A[:, :2]))))
big = cv2.resize(op, None, fx=1 / s, fy=1 / s, interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
ox, oy = A[0, 2] / s, A[1, 2] / s
x0, y0 = int(round(ox)) - (PW - 1080) // 2, int(round(oy)) - (PH - 1920) // 2
canvas = np.zeros((PH, PW, 3), np.float32)
sx0, sy0 = max(0, x0), max(0, y0)
crop = big[sy0:y0 + PH, sx0:x0 + PW]
canvas[sy0 - y0:sy0 - y0 + crop.shape[0], sx0 - x0:sx0 - x0 + crop.shape[1]] = crop
if x0 < 0 or y0 < 0 or x0 + PW > big.shape[1] or y0 + PH > big.shape[0]:   # outpaint a little short: replicate its edge
    m = (canvas.sum(2) == 0).astype(np.uint8)
    canvas = cv2.inpaint(np.clip(canvas, 0, 255).astype(np.uint8), m, 3, cv2.INPAINT_TELEA).astype(np.float32)
L, T = (PW - 1080) // 2, (PH - 1920) // 2
under = canvas[T:T + 1920, L:L + 1080].copy()
band = 48
w = np.ones((1920, 1080), np.float32)
r = np.minimum.reduce([np.arange(1080)[None, :].repeat(1920, 0), np.arange(1080)[::-1][None, :].repeat(1920, 0),
                       np.arange(1920)[:, None].repeat(1080, 1), np.arange(1920)[::-1][:, None].repeat(1080, 1)]).astype(np.float32)
w = np.clip(r / band, 0, 1); w = 0.5 - 0.5 * np.cos(np.pi * w)
canvas[T:T + 1920, L:L + 1080] = plate * w[..., None] + under * (1 - w[..., None])
cv2.imwrite(sys.argv[3], np.clip(canvas, 0, 255).astype(np.uint8))
print(f'{sys.argv[3]}: inliers {n}, scale {s:.3f}, plate at ({ox:.0f},{oy:.0f}) in the outpaint')
