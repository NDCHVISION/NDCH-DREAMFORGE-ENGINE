"""MOTICLIPS 005, shot 3: three hammer blows, made in code from slide 03 and its clean plate (no video model).
The right arm and hammer turn about an elbow outside the frame; the nail goes down in three stages, each on a beat.
Contact is exact: the hammer face stops on the nail head, never through it. Used by render.py; run alone for a contact sheet."""
import cv2, numpy as np
A = cv2.imread('slides/03_the_nail_v1.png'); P = cv2.imread('slides/03_the_nail_clean_plate.png')
BASE = cv2.imread('slides/03_the_nail_bearer_plate.png')     # the same plate with the timber the nail bites into (cold viewer: "you can't nail wood to a rope")
h, w = A.shape[:2]
PIV = (1500.0, 800.0)                       # elbow, off frame right
FACE = np.array([372.0, 884.0])             # middle of the hammer face in the slide
HEAD_Y, BASE_Y, NX = 908.0, 1001.0, 373.0   # nail: top of the head, where it enters the wood
SINK = [0.0, 30.0, 61.0, 88.0]              # after 0, 1, 2, 3 blows; the last one is flush
def _mattes():
    d = cv2.absdiff(A, P).max(2); m = (d > 14).astype(np.uint8)
    arm = m.copy(); arm[888:, :560] = 0; arm[:440] = 0; arm[:, :300] = 0
    arm = cv2.morphologyEx(arm, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
    n, l, s, _ = cv2.connectedComponentsWithStats(arm); arm = (l == 1 + np.argmax(s[1:, 4])).astype(np.uint8)
    gc = np.full((h, w), cv2.GC_BGD, np.uint8); gc[cv2.dilate(arm, np.ones((5, 5), np.uint8)) > 0] = cv2.GC_PR_BGD
    gc[arm > 0] = cv2.GC_PR_FGD; gc[cv2.erode(arm, np.ones((21, 21), np.uint8)) > 0] = cv2.GC_FGD
    # slivers of the old background the key keeps: beside the head, and the rope behind the handle and the glove
    for poly in ([(300, 510), (386, 505), (362, 535), (330, 590), (314, 650), (313, 735), (328, 765), (328, 835), (317, 845), (300, 845)],
                 [(560, 776), (634, 794), (634, 830), (560, 830)], [(640, 610), (716, 610), (690, 640), (660, 684), (640, 684)]):
        cv2.fillPoly(gc, [np.int32(poly)], cv2.GC_BGD)
    cv2.grabCut(A, gc, None, np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_MASK)
    f = ((gc == 1) | (gc == 3)).astype(np.uint8)
    n, l, s, _ = cv2.connectedComponentsWithStats(f); f = (l == 1 + np.argmax(s[1:, 4])).astype(np.uint8)
    f = cv2.morphologyEx(f, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)); f = cv2.morphologyEx(f, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    arm = np.clip(cv2.GaussianBlur(f.astype(np.float32), (0, 0), 1.1) * 1.35 - .25, 0, 1)
    nail = np.zeros((h, w), np.uint8)       # drawn by shape: a head and a shank, cleaner than any difference key here
    cv2.ellipse(nail, (373, 919), (24, 12), 0, 0, 360, 255, -1); cv2.rectangle(nail, (366, 922), (381, 1001), 255, -1)
    return arm, cv2.GaussianBlur(nail.astype(np.float32) / 255, (0, 0), .8)
ARM, NAIL = _mattes()
def over(dst, src, a): a = a[..., None]; return dst * (1 - a) + src * a
def arm_at(img, deg):
    """deg > 0 lifts the hammer."""
    M = cv2.getRotationMatrix2D(PIV, -deg, 1.0)
    pm = cv2.warpAffine(A.astype(np.float32) * ARM[..., None], M, (w, h), flags=cv2.INTER_CUBIC); a = np.clip(cv2.warpAffine(ARM, M, (w, h), flags=cv2.INTER_LINEAR), 0, 1)
    return img * (1 - a[..., None]) + np.clip(pm, 0, 255)
def face_y(deg):
    r = np.radians(deg); d = FACE - PIV; return PIV[1] + d[0] * np.sin(r) + d[1] * np.cos(r)
def contact(k):
    """Angle at which the face rests on the nail head after k blows."""
    lo, hi = -9.0, 3.0
    for _ in range(40):
        mid = (lo + hi) / 2
        if face_y(mid) > HEAD_Y + SINK[k]: lo = mid
        else: hi = mid
    return (lo + hi) / 2
C = [contact(k) for k in range(4)]
TOP = [13.0, 14.5, 17.0]
def angle(t, blows, s0):
    """Aim over the nail, lift, strike; fast down, a small rebound, up again."""
    e = lambda x: x * x * (3 - 2 * x)
    for k, b in enumerate(blows):
        fall = .10
        if t < b - fall:
            a0 = 0.0 if k == 0 else C[k] + 1.2; st = b - .62 if k == 0 else blows[k - 1] + .07
            if t < st: return (a0 + .45 * np.sin((t - s0) * 3.2)) if k == 0 else C[k] + 1.2 * (t - blows[k - 1]) / .07
            u = min(1, (t - st) / (b - fall - st)); return a0 + (TOP[k] - a0) * e(u)
        if t < b: u = (t - b + fall) / fall; return TOP[k] + (C[k] - TOP[k]) * u * u
        if k == len(blows) - 1:
            if t < b + .05: return C[3]
            u = min(1, (t - b - .05) / .42); return C[3] + 2.0 * e(u)
        if t < b + .035: return C[k + 1]
    return C[3]
def frame(t, blows, s0, fps=30, sub=28):
    """One full-size slide frame. Motion blur by averaging the arm over the shutter; the contact frame stays sharp."""
    k = sum(t >= b - 1e-6 for b in blows); base = BASE.astype(np.float32)
    if k < 3:
        s = SINK[k]; M = np.float32([[1, 0, 0], [0, 1, s]])
        n = cv2.warpAffine(A, M, (w, h)).astype(np.float32); a = cv2.warpAffine(NAIL, M, (w, h)); a[int(BASE_Y):] = 0
        base = over(base, n, a)
    else:                                   # flush: the same head as the finished nail beside it
        src = P[975:1035, 535:641].astype(np.float32); yy, xx = np.mgrid[0:60, 0:106]
        a = np.clip(1.9 - 1.55 * np.sqrt(((xx - 53) / 33.0) ** 2 + ((yy - 31) / 19.0) ** 2), 0, 1).astype(np.float32)
        y0, x0 = int(BASE_Y) - 34, int(NX) - 53; base[y0:y0 + 60, x0:x0 + 106] = over(base[y0:y0 + 60, x0:x0 + 106], src, a)
    ts = [t + (i / sub - .5) * .5 / fps for i in range(sub)]
    hit = any(0 <= t - b < 1 / fps for b in blows)
    if hit: ts = [t]
    angs = [angle(x, blows, s0) for x in ts]
    if max(angs) - min(angs) < .05: out = arm_at(base, angs[len(angs) // 2])
    else: out = np.mean([arm_at(base, a) for a in angs], axis=0)
    rng = np.random.default_rng(11)         # chips and dust thrown at each blow, falling back under gravity
    lay = np.zeros((h, w), np.float32)
    for bi, b in enumerate(blows):
        u = t - b
        for _ in range(34):
            vx, vy, r, g = rng.normal(0, 260), -rng.uniform(120, 620), rng.uniform(1.0, 3.4), rng.uniform(.5, 1)
            if 0 <= u < .5:
                x, y = NX + vx * u, BASE_Y - 6 + vy * u + 1700 * u * u
                if y < BASE_Y + 60: cv2.circle(lay, (int(x * 8), int(y * 8)), int(r * 8), float(g * (1 - u / .5)), -1, cv2.LINE_AA, 3)
        if 0 <= u < .35:
            yy, xx = np.mgrid[880:1060, 230:520]; R = 40 + 260 * u
            lay[880:1060, 230:520] += (.09 * (1 - u / .35) * np.exp(-(((xx - NX) / R) ** 2 + ((yy - BASE_Y + 14) / (R * .42)) ** 2))).astype(np.float32)
    lay = cv2.GaussianBlur(lay, (0, 0), 1.0); out = over(out, np.full_like(out, (150, 196, 232)), np.clip(lay, 0, .9))
    return np.clip(out, 0, 255).astype(np.uint8)
if __name__ == '__main__':
    B = lambda n: .03 + .4665 * n; bl = [B(13), B(14), B(15)]; s0 = B(10)
    print('contact angles', [round(c, 2) for c in C])
    ims = [cv2.putText(cv2.resize(frame(t, bl, s0)[300:1100, 60:924], None, fx=.5, fy=.5), f'{t:.2f}', (8, 26), 0, .8, (0, 255, 255), 2) for t in (4.75, 5.8, 5.98, 6.05, bl[0], bl[0] + .12, 6.4, bl[1], bl[1] + .1, bl[2] - .04, bl[2], 7.4)]
    cv2.imwrite('hammer_sheet.jpg', np.vstack([np.hstack(ims[i:i + 4]) for i in (0, 4, 8)]))
