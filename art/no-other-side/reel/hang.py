"""MOTICLIPS 005, ONE BOARD, made in code from one still (no video model): he drops the length of his line, it goes tight,
he swings from the carabiner; the broken halves fall on into the gorge. The bridge never moves: that is the point of the shot."""
import cv2, numpy as np
A = cv2.imread('slides/03b_one_board_v4.png'); h, w = A.shape[:2]; PIV = (521.0, 458.0); FALL = .40
def _cut():
    gc = np.full((h, w), cv2.GC_BGD, np.uint8); gc[700:1365, 270:810] = cv2.GC_PR_BGD
    body = np.int32([(520, 835), (560, 715), (640, 715), (650, 790), (720, 900), (800, 960), (770, 1020), (700, 980), (610, 940), (600, 1080), (615, 1200), (625, 1340), (550, 1350), (545, 1200), (490, 1040), (430, 1060), (450, 1190), (440, 1235), (345, 1255), (365, 1150), (320, 1050), (350, 980), (450, 950), (460, 880), (370, 920), (300, 955), (285, 900), (390, 860), (480, 800)])
    cv2.fillPoly(gc, [body], cv2.GC_PR_FGD)
    for a, b, r in (((560, 850), (540, 960), 45), ((560, 1040), (585, 1230), 22), ((470, 990), (350, 1040), 20), ((375, 1080), (395, 1180), 18), ((640, 860), (690, 920), 14), ((470, 850), (400, 890), 9), ((605, 745), (590, 780), 22), ((580, 1300), (590, 1320), 18), ((395, 1215), (420, 1205), 12), ((580, 981), (601, 986), 13), ((598, 1000), (600, 1070), 8)): cv2.line(gc, a, b, cv2.GC_FGD, r)
    cv2.grabCut(A, gc, None, np.zeros((1, 65)), np.zeros((1, 65)), 8, cv2.GC_INIT_WITH_MASK); m = ((gc == 1) | (gc == 3)).astype(np.uint8)
    n, l, s, _ = cv2.connectedComponentsWithStats(m); m = (l == 1 + np.argmax(s[1:, 4])).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)); m[462:840, 514:528] = 1
    c_, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); cv2.drawContours(m, c_, -1, 1, -1)      # no holes in him
    halves = []
    for x0, y0, x1, y1 in ((352, 1316, 482, 1428), (488, 1370, 612, 1448)):
        g = np.full((h, w), cv2.GC_BGD, np.uint8); g[y0:y1, x0:x1] = cv2.GC_PR_BGD; d = cv2.absdiff(A, cv2.GaussianBlur(A, (0, 0), 40)).max(2); g[(d > 34) & (g == cv2.GC_PR_BGD)] = cv2.GC_PR_FGD
        cv2.grabCut(A, g, None, np.zeros((1, 65)), np.zeros((1, 65)), 5, cv2.GC_INIT_WITH_MASK); q = ((g == 1) | (g == 3)).astype(np.uint8)
        n, l, s, _ = cv2.connectedComponentsWithStats(q); halves.append((l == 1 + np.argmax(s[1:, 4])).astype(np.uint8))
    soft = lambda q: np.clip(cv2.GaussianBlur(q.astype(np.float32), (0, 0), 1.0) * 1.3 - .2, 0, 1)
    hole = np.zeros((h, w), np.uint8); hole[1300:1470, 340:625] = 1; hole |= cv2.dilate(m, np.ones((31, 31), np.uint8)); hole[950:1010, 575:660] = 1; hole[1300:1480, 400:560] = 1; hole[:596] = 0; hole[596:845, 504:538] = 1
    A2 = A.copy(); XL, XR = 509, 534                         # the line comes out of the plate: rope, deck edge and drip edge are joined across it, each along its own slope
    kl, kr, ys = [455, 511, 534, 576, 660], [455, 504, 543, 570, 660], np.arange(464, 640)
    for x in range(XL + 1, XR):
        f = (x - XL) / (XR - XL); kn = [(1 - f) * a + f * b for a, b in zip(kl, kr)]; yl = np.interp(ys, kn, kl); yr = np.interp(ys, kn, kr); q = f * f * (3 - 2 * f)
        l, r = (np.stack([np.interp(yy, np.arange(h), A[:, xx, c].astype(np.float32)) for c in range(3)], 1) for yy, xx in ((yl, 2 * XL - x), (yr, 2 * XR - x)))
        A2[ys, x] = (l * (1 - q) + r * q).astype(np.uint8)
    small = cv2.resize(A2, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA); hs = cv2.resize(hole, (small.shape[1], small.shape[0]), interpolation=cv2.INTER_NEAREST); hs = cv2.dilate(hs, np.ones((3, 3), np.uint8))
    bg = cv2.GaussianBlur(cv2.resize(cv2.inpaint(small, hs, 9, cv2.INPAINT_TELEA), (w, h), interpolation=cv2.INTER_CUBIC), (0, 0), 6).astype(np.float32)
    ho = cv2.GaussianBlur(hole.astype(np.float32), (0, 0), 5)[..., None]; plate = A2 * (1 - ho) + (bg + np.random.default_rng(2).normal(0, 2.2, (h, w, 1))) * ho
    return soft(m), [soft(q) for q in halves], plate.astype(np.float32)
MAN, HALVES, PLATE = _cut()
def over(d, s, a): a = a[..., None]; return d * (1 - a) + s * a
def frame(u):
    """u seconds after the shot starts."""
    im = PLATE.copy()
    if u < FALL: f = u / FALL; up = 285 * (1 - f * f); ang = 0
    else: v = u - FALL; up = 26 * np.exp(-v * 3.6) * np.sin(v * 13) - 0; ang = 5.2 * np.exp(-v * .42) * np.sin(v * 2.35 + .25)
    M = cv2.getRotationMatrix2D(PIV, float(ang), 1.0); M[1, 2] -= up; am = cv2.warpAffine(MAN, M, (w, h)); s = cv2.warpAffine(A, M, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    am[:462] = 0
    for i, (q, c, spin) in enumerate(zip(HALVES, ((415, 1372), (549, 1410)), (-70, 85))):   # behind him, falling on
        v = u - FALL; dy = 330 * v + 520 * v * v if v > 0 else -(FALL - u) * 1300; R = cv2.getRotationMatrix2D(c, spin * v, max(.35, 1 - .18 * max(0, v))); R[1, 2] += dy; R[0, 2] += (-60 if i == 0 else 50) * v
        im = over(im, cv2.warpAffine(A, R, (w, h), borderMode=cv2.BORDER_REPLICATE), cv2.warpAffine(q, R, (w, h)))
    if u < FALL:                                              # he is moving fast: blur him along the fall
        n = 1 + 2 * int(8 + 26 * u / FALL); s = cv2.blur(s, (1, n)); am = cv2.blur(am, (1, n)); am[:462] = 0
    return np.clip(over(im, s, am), 0, 255).astype(np.uint8)
if __name__ == '__main__':
    cv2.imwrite('hang.jpg', np.hstack([cv2.resize(x, (300, 450)) for x in (np.repeat((MAN * 255).astype(np.uint8)[..., None], 3, 2), PLATE.astype(np.uint8), frame(.12), frame(.34), frame(.6), frame(1.2), frame(2.2))]))
