"""005 slide 04: paint out two cloth scraps that blow against the wind (rule 38). python3 fix_04_cloth.py in.png out.png"""
import sys, cv2, numpy as np
a = cv2.imread(sys.argv[1]); o = a.copy()
C = lambda p: (np.array(p, np.float32) / 2.4 + [230, 270]).round().astype(np.int32)
UP = C([(296,222),(425,178),(570,156),(592,148),(620,100),(660,84),(752,80),(757,108),(738,131),(700,140),(640,157),(580,167),(540,204),(500,240),(442,274),(425,290),(412,264),(340,254)])
LO = C([(56,424),(110,404),(200,380),(290,390),(348,376),(322,420),(296,455),(286,492),(262,538),(238,545),(200,494),(168,468),(100,449)])
for poly, (dx, dy) in ((UP, (0, -96)), (LO, (-26, -72))):
    m = np.zeros(a.shape[:2], np.uint8); cv2.fillPoly(m, [poly], 255)
    src = cv2.warpAffine(o, np.float32([[1, 0, -dx], [0, 1, -dy]]), (a.shape[1], a.shape[0]))   # texture from (dx,dy) away
    out_m = cv2.dilate(m, np.ones((7, 7), np.uint8))
    coat = np.zeros_like(m); 
    base = cv2.inpaint(o, m, 9, cv2.INPAINT_TELEA).astype(np.float32)
    lo = cv2.GaussianBlur(base, (0, 0), 11); tex = src.astype(np.float32) - cv2.GaussianBlur(src.astype(np.float32), (0, 0), 11)
    # low tones come from the mist outside the polygon only (never from the coat side)
    bright = cv2.GaussianBlur(src.astype(np.float32), (0, 0), 11)
    k = cv2.GaussianBlur(m, (0, 0), 1.6).astype(np.float32)[..., None] / 255
    ring = cv2.dilate(m, np.ones((25, 25), np.uint8)) & ~cv2.dilate(m, np.ones((5, 5), np.uint8))
    lum = o.mean(2); ok = (ring > 0) & (lum > 85)
    gain = np.median(o[ok], axis=0) / np.median(bright[m > 0], axis=0)
    o = (o * (1 - k) + (bright * gain + tex) * k).clip(0, 255).astype(np.uint8)
cv2.imwrite(sys.argv[2], o)
