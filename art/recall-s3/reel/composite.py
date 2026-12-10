"""Put a textless 2:3 RECALL S2 master back, pixel-exact, into its outpaint (art at 87% width, all sides outpainted),
giving a 1242x2208 plate: the 1080x1920 frame with camera room on every side. The art sits at plate cols 81-1161,
rows 294-1914 (1080x1620). Only its outer 48 px feather into the outpaint.
usage: python3 composite.py art.png outpaint.webp out.png"""
import sys, numpy as np, cv2
from PIL import Image
PW, PH, L, T, AW, AH = 1242, 2208, 81, 294, 1080, 1620
art = cv2.resize(cv2.imread(sys.argv[1]), (AW, AH), interpolation=cv2.INTER_LANCZOS4)
op = np.array(Image.open(sys.argv[2]).convert('RGB'))[:, :, ::-1].copy()
g1 = cv2.cvtColor(art, cv2.COLOR_BGR2GRAY); g2 = cv2.cvtColor(op, cv2.COLOR_BGR2GRAY)
orb = cv2.ORB_create(6000); k1, d1 = orb.detectAndCompute(g1, None); k2, d2 = orb.detectAndCompute(g2, None)
m = sorted(cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True).match(d1, d2), key=lambda x: x.distance)[:800]
A, inl = cv2.estimateAffinePartial2D(np.float32([k1[x.queryIdx].pt for x in m]), np.float32([k2[x.trainIdx].pt for x in m]),
                                     method=cv2.RANSAC, ransacReprojThreshold=3.0)
s = float(np.sqrt(abs(np.linalg.det(A[:, :2]))))
big = cv2.resize(op, None, fx=1 / s, fy=1 / s, interpolation=cv2.INTER_LANCZOS4)
ox, oy = A[0, 2] / s, A[1, 2] / s
M = np.float32([[1, 0, L - ox], [0, 1, T - oy]])
canvas = cv2.warpAffine(big, M, (PW, PH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
# keep the outpaint in the master's night palette: cold blue is pulled to neutral-warm and daylight-bright sky is
# compressed (the master's own pixels are untouched; it is pasted back on top below)
lab = cv2.cvtColor(np.clip(canvas, 0, 255).astype(np.uint8), cv2.COLOR_BGR2LAB).astype(np.float32)
Lc, ac, bc = lab[..., 0], lab[..., 1], lab[..., 2]
cold = np.clip((128 - bc) / 6, 0, 1)
bc = np.where(bc < 128, 128 + (bc - 128) * 0.15, bc) + 6 * cold
ac = 128 + (ac - 128) * (1 - 0.7 * cold)
Lc = Lc * (1 - 0.35 * cold)
knee = 150.0
Lc = np.where(Lc > knee, knee + (Lc - knee) * 0.35, Lc)
canvas = cv2.cvtColor(np.clip(np.dstack([Lc, ac, bc]), 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR).astype(np.float32)
under = canvas[T:T + AH, L:L + AW]
r = np.minimum.reduce([np.arange(AW)[None].repeat(AH, 0), np.arange(AW)[::-1][None].repeat(AH, 0),
                       np.arange(AH)[:, None].repeat(AW, 1), np.arange(AH)[::-1][:, None].repeat(AW, 1)]).astype(np.float32)
w = 0.5 - 0.5 * np.cos(np.pi * np.clip(r / 48, 0, 1))
canvas[T:T + AH, L:L + AW] = art * w[..., None] + under * (1 - w[..., None])
cv2.imwrite(sys.argv[3], np.clip(canvas, 0, 255).astype(np.uint8))
print(f'{sys.argv[3]}: inliers {int(inl.sum())}, scale {s:.3f}, art at ({ox:.0f},{oy:.0f})')
