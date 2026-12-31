"""ONE BOARD: opens the slot of exactly one board right through the deck of ChatGPT's V1 (its underside was still closed;
V2 opened it but lost five boards). The slot follows the slant of the underside; mist comes from just below the deck."""
import cv2, numpy as np, sys
a = cv2.imread(sys.argv[1]).astype(np.float32); h, w = a.shape[:2]; S = 4
P = np.array([(484, 497), (566, 482), (567, 500), (703, 551), (703, 556), (606, 570), (484, 521)], np.float32)
m = np.zeros((h * S, w * S), np.uint8); cv2.fillPoly(m, [np.int32(P * S)], 255); m = cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32)[..., None] / 255
mist = cv2.GaussianBlur(np.roll(a, -92, 0), (0, 0), 2.2) * .5 + np.roll(a, -92, 0) * .5
up = cv2.GaussianBlur(np.roll(a, 62, 0), (0, 0), 9); g = np.clip((np.mgrid[0:h, 0:w][0] - 486) / 30, 0, 1).astype(np.float32)[..., None]
mist = up * (1 - g) + mist * g                                # above the deck line it is the mist behind the rail
o = a * (1 - m) + mist * m
edge = np.zeros((h * S, w * S), np.uint8)                     # the sawn side of the next board, seen through the slot
cv2.fillPoly(edge, [np.int32(np.array([(567, 497), (703, 547), (703, 556), (690, 556), (567, 509)], np.float32) * S)], 255)
e = cv2.resize(edge, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32)[..., None] / 255; wood = np.roll(a, (0, 104), (0, 1)); wood = np.full_like(a, (44, 62, 84)) * (.75 + .5 * cv2.GaussianBlur(np.random.default_rng(1).random((h, w)).astype(np.float32), (0, 0), 1.3)[..., None])
o = o * (1 - e * .9) + wood * e * .9
def rope(o, p, q, r):                                         # the two main ropes still cross the opening
    n = int(np.hypot(q[0] - p[0], q[1] - p[1]) * 2); L = np.zeros((h * S, w * S, 3), np.float32); M = np.zeros((h * S, w * S), np.uint8)
    for i in range(n):
        x, y = p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n; s = .80 + .14 * np.sin(i * .9)
        cv2.circle(L, (int(x * S), int(y * S)), int(r * S), tuple(float(c * s) for c in (78, 108, 142)), -1); cv2.circle(M, (int(x * S), int(y * S)), int(r * S), 255, -1)
    L = cv2.resize(L, (w, h), interpolation=cv2.INTER_AREA); M = cv2.resize(M, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32)[..., None] / 255
    return o * (1 - M) + L
o = rope(o, (484, 512), (567, 494), 2.8); o = rope(o, (606, 565), (702, 551), 2.2)
o[470:600, 516:526] = a[470:600, 516:526]                     # the safety line passes in front of all of it
cv2.imwrite(sys.argv[2], np.clip(o, 0, 255).astype(np.uint8))
