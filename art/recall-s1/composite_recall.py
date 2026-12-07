"""Put an approved 4:5 RECALL slide back, pixel-exact, into its outpaint (slide at 87% width, all sides
outpainted), giving a 1242x2208 plate: the 1080x1920 frame with ~7.5% of extra world on every side.
The slide sits at plate rows 429-1779, cols 81-1161. Only its outer 48 px feather into the outpaint.
Letters the outpaint smeared into the side margins (it continues the slide's line and wordmark) are inpainted out.
usage: python3 composite_recall.py slide.png outpaint.webp out.png"""
import sys, numpy as np, cv2
from PIL import Image
PW, PH, L, T = 1242, 2208, 81, 429
slide = cv2.imread(sys.argv[1]); op = np.array(Image.open(sys.argv[2]).convert('RGB'))[:, :, ::-1].copy()
g1 = cv2.cvtColor(slide, cv2.COLOR_BGR2GRAY); g2 = cv2.cvtColor(op, cv2.COLOR_BGR2GRAY)
orb = cv2.ORB_create(6000); k1, d1 = orb.detectAndCompute(g1, None); k2, d2 = orb.detectAndCompute(g2, None)
m = sorted(cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True).match(d1, d2), key=lambda x: x.distance)[:800]
A, inl = cv2.estimateAffinePartial2D(np.float32([k1[x.queryIdx].pt for x in m]), np.float32([k2[x.trainIdx].pt for x in m]),
                                     method=cv2.RANSAC, ransacReprojThreshold=3.0)
s = float(np.sqrt(abs(np.linalg.det(A[:, :2]))))
big = cv2.resize(op, None, fx=1 / s, fy=1 / s, interpolation=cv2.INTER_LANCZOS4)
ox, oy = A[0, 2] / s, A[1, 2] / s
M = np.float32([[1, 0, L - ox], [0, 1, T - oy]])
canvas = cv2.warpAffine(big, M, (PW, PH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
# letters smeared into the margins beside the slide (bright, unsaturated, thin): inpaint them out
hsv = cv2.cvtColor(canvas, cv2.COLOR_BGR2HSV)
let = (hsv[..., 2] > 55).astype(np.uint8)          # the band behind the line is near black: anything lit there is a smeared letter
zone = np.zeros((PH, PW), np.uint8)
for (y0, y1) in [(0.0, 0.07), (0.60, 0.80)]:       # header and line/wordmark bands of the slide
    a, b = T + int(y0 * 1350) - 20, T + int(y1 * 1350) + 20
    zone[a:b, :L + 30] = 1; zone[a:b, L + 1080 - 30:] = 1
hole = cv2.dilate(let * zone, np.ones((7, 7), np.uint8))
canvas = cv2.inpaint(canvas, hole, 6, cv2.INPAINT_TELEA)
under = canvas[T:T + 1350, L:L + 1080].astype(np.float32)
for (y0, y1) in [(0.0, 0.07), (0.60, 0.80)]:       # in the text bands the slide's own edge stays, no feather
    a, b = int(y0 * 1350), int(y1 * 1350)
    under[a:b, :60] = slide[a:b, :60]; under[a:b, -60:] = slide[a:b, -60:]   # only the side edges: top/bottom still feather
r = np.minimum.reduce([np.arange(1080)[None].repeat(1350, 0), np.arange(1080)[::-1][None].repeat(1350, 0),
                       np.arange(1350)[:, None].repeat(1080, 1), np.arange(1350)[::-1][:, None].repeat(1080, 1)]).astype(np.float32)
w = 0.5 - 0.5 * np.cos(np.pi * np.clip(r / 48, 0, 1))
out = canvas.astype(np.float32); out[T:T + 1350, L:L + 1080] = slide * w[..., None] + under * (1 - w[..., None])
cv2.imwrite(sys.argv[3], np.clip(out, 0, 255).astype(np.uint8))
print(f'{sys.argv[3]}: inliers {int(inl.sum())}, scale {s:.3f}, slide at ({ox:.0f},{oy:.0f}), letter px removed {int(hole.sum())}')
