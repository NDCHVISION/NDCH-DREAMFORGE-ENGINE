"""PULLED BACK: put the bowstring in his hand (owner, Dec 22, 2026).

In 01 PULL, 03 AIM and the release clip (made from 01) the upper half of the string ran behind his face or to his
ear while the fingers held nothing, and in 01 the arrow started at his mouth. This erases that half and draws it
straight from the bow tip, in front of his face, to his fingers, with the arrow's nock on it.

python3 strings.py  -> writes pose/pick_01_pull_v4.png and pose/pick_03_aim_v3.png
"""
import os
import cv2
import numpy as np

HUB = os.environ.get('HUB', os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')))
POSE = HUB + '/art/pulled-back/pose/'
SH = 4                                                      # sub-pixel bits


def poly(shape, pts, th):
    m = np.zeros(shape[:2], np.uint8)
    cv2.polylines(m, [np.round(np.array(pts) * 2 ** SH).astype(np.int32)], False, 255, th, cv2.LINE_AA, SH)
    return m.astype(np.float32) / 255


def erase(im, pts, th):
    m = (poly(im.shape, pts, th) > 0.05).astype(np.uint8) * 255
    out = cv2.inpaint(im, m, 5, cv2.INPAINT_TELEA)
    g = np.random.default_rng(2).normal(0, 2.0, im.shape[:2])[..., None]          # the plate's grain back on the patch
    a = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 1.2)[..., None]
    return np.clip(im * (1 - a) + (out + g) * a, 0, 255).astype(np.uint8)


def patch(im, pts, th, shift):
    """replace a thin line over hair or skin with the texture beside it (inpainting smears it)"""
    m = cv2.GaussianBlur((poly(im.shape, pts, th) > 0.05).astype(np.float32), (0, 0), 0.8)[..., None]
    src = cv2.warpAffine(im, np.float32([[1, 0, -shift[0]], [0, 1, -shift[1]]]), im.shape[1::-1], borderMode=cv2.BORDER_REFLECT)
    return np.clip(im * (1 - m) + src * m, 0, 255).astype(np.uint8)


def string(im, a, b, soft=0.0, skin=None):
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / np.linalg.norm(b - a); n = np.array([-d[1], d[0]])
    if n[0] < 0: n = -n                                       # n points to the lit side (right)
    out = im.astype(np.float32)
    if skin is not None:                                      # its shadow, only where it lies over him
        s = cv2.GaussianBlur(poly(im.shape, [a - n * 5 + [0, 3], b - n * 5 + [0, 3]], 5), (0, 0), 2.6) * skin
        out *= 1 - 0.45 * s[..., None]
    core, lit = poly(im.shape, [a, b], 4), poly(im.shape, [a + n * 1.1, b + n * 1.1], 1)
    if soft: core, lit = cv2.GaussianBlur(core, (0, 0), soft), cv2.GaussianBlur(lit, (0, 0), soft)
    out = out * (1 - 0.95 * core[..., None]) + np.array([20, 18, 17], np.float32) * 0.95 * core[..., None]
    out = out * (1 - 0.62 * lit[..., None]) + np.array([112, 146, 170], np.float32) * 0.62 * lit[..., None]
    return np.clip(out, 0, 255).astype(np.uint8)


def feather():
    """the bone fletching off the arrow in 05 MARK, laid level"""
    p = cv2.imread(POSE + 'pick_05_mark_v1.png'); k = 1920 / p.shape[0]
    p = cv2.resize(p, None, fx=k, fy=k, interpolation=cv2.INTER_LANCZOS4)[500:1050, 250:1150].astype(np.float32)
    v = np.zeros(p.shape[:2], np.float32)
    cv2.fillPoly(v, [np.array([(484, 236), (512, 200), (560, 170), (632, 152), (672, 180), (674, 214), (626, 266), (548, 276), (492, 258)], np.int32)], 1.0)
    v *= np.clip((p.max(2) - 78) / 30, 0, 1)
    M = cv2.getRotationMatrix2D((580., 219.), -13.5, 1.0); M[0, 2] += 110 - 580; M[1, 2] += 70 - 219
    return cv2.warpAffine(p * v[..., None], M, (220, 140)), cv2.warpAffine(v, M, (220, 140))


FE, FA = (x[:, ::-1].copy() for x in feather())            # flipped: here the arrow points right, the barbs sweep back

# 01 PULL, points on the 1280x1920 plate
TIP, FIST = (799.0, 174.0), (556.0, 717.0)
OLD_SKY = [(797, 180), (613, 641)]
OLD_FACE = [(613.5, 641), (605, 661), (600, 676)]              # thin here: his nose sits right behind it
Y = 698.0


def nock_x(tip, fist, y):
    return tip[0] + (fist[0] - tip[0]) * (y - tip[1]) / (fist[1] - tip[1])


def fix_pull(im, f=lambda p: p, k=1.0, soft=0.0):
    """f maps plate points to this image; k is its scale"""
    im = erase(im, [f(p) for p in OLD_SKY], 9 if soft == 0 else 12)
    im = erase(im, [f(p) for p in OLD_FACE], 3)
    nx = nock_x(TIP, FIST, Y)
    skin = np.zeros(im.shape[:2], np.float32)
    cv2.fillPoly(skin, [np.array([f(p) for p in [(480, 560), (598, 560), (604, 640), (618, 662), (606, 690), (604, 712), (598, 735), (480, 735)]]).astype(np.int32)], 1.0)
    skin = cv2.GaussianBlur(skin, (0, 0), 1.5)
    # the arrow carried back from his lips to the string
    a, b = f((nx + 2, Y + 0.6)), f((632, Y - 0.4))
    out = im.astype(np.float32)
    s = cv2.GaussianBlur(poly(im.shape, [np.array(a) + [0, 7], np.array(f((606, Y))) + [0, 7]], 5), (0, 0), 2.6) * skin
    out *= 1 - 0.5 * s[..., None]
    for dy, th, col, o in ((0, 7, (20, 24, 34), 1.0), (-1.0, 3, (78, 120, 168), 0.95), (-1.8, 1, (150, 190, 225), 0.6)):
        m = poly(im.shape, [np.array(a) + [0, dy], np.array(b) + [0, dy]], th)
        if soft: m = cv2.GaussianBlur(m, (0, 0), soft)
        m[:, int(b[0]) - 14:int(b[0])] *= np.linspace(1, 0, 14); m[:, int(b[0]):] = 0
        out = out * (1 - o * m[..., None]) + np.array(col, np.float32) * o * m[..., None]
    q = 0.32 * k; w, h = int(220 * q), int(140 * q)
    fe, fa = cv2.resize(FE, (w, h), interpolation=cv2.INTER_AREA), cv2.resize(FA, (w, h), interpolation=cv2.INTER_AREA)
    if soft: fe, fa = cv2.GaussianBlur(fe, (0, 0), soft * .8), cv2.GaussianBlur(fa, (0, 0), soft * .8)
    x, y = f((nx + 8, Y)); x, y = int(round(x)), int(round(y - h / 2))
    out[y:y + h, x:x + w] = out[y:y + h, x:x + w] * (1 - fa[..., None]) + fe * 0.72
    m = poly(im.shape, [np.array(a), np.array(f((nx + 16, Y)))], 7)                 # black nock
    out = out * (1 - 0.9 * m[..., None]) + np.array([18, 18, 20], np.float32) * 0.9 * m[..., None]
    return string(np.clip(out, 0, 255).astype(np.uint8), f(TIP), f(FIST), soft, skin)


def fix_aim(im):
    im = erase(im, [(741, 186), (780, 282), (880, 534)], 13)            # open sky
    im = patch(im, [(878, 529), (890, 560), (911, 611)], 7, (-10, 0))     # sky beside his brow
    im = patch(im, [(912.5, 614), (924, 648), (932, 670)], 4, (6, -1))    # hairline
    im = patch(im, [(933, 673), (936, 682), (946, 714), (950, 724)], 3, (-5, 1))      # sideburn
    return string(im, (735, 174), (911, 792))


def up(n):
    im = cv2.imread(POSE + n); s = 1920 / im.shape[0]
    return cv2.resize(im, (round(im.shape[1] * s), 1920), interpolation=cv2.INTER_LANCZOS4)


if __name__ == '__main__':
    cv2.imwrite(POSE + 'pick_01_pull_v4.png', fix_pull(up('pick_01_pull_v3.png')))
    cv2.imwrite(POSE + 'pick_03_aim_v3.png', fix_aim(up('pick_03_aim_v2.png')))
