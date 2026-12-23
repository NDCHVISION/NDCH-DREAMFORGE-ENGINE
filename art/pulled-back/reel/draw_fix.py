"""The true full draw for 01 PULL and the 04 RELEASE clip (v4, Dec 22, 2026).

01_draw_gemini.png is 01 PULL v3 redrawn by Gemini with the hand at his jaw and string and arrow meeting at his
fingers. It lines up with v3 to under a pixel, so only his head, hand, the string and the arrow are taken from it.
"""
import os
import cv2
import numpy as np
HUB = os.environ.get('HUB', os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')))
POSE = HUB + '/art/pulled-back/pose/'


def draw_mask():
    m = np.zeros((1920, 1280), np.uint8)
    cv2.fillPoly(m, [np.array([(405, 505), (560, 490), (640, 560), (690, 665), (690, 725), (640, 770), (600, 815), (400, 825), (395, 700)], np.int32)], 255)
    cv2.line(m, (800, 172), (585, 660), 255, 46)                         # upper string
    cv2.fillPoly(m, [np.array([(520, 740), (600, 740), (965, 1255), (925, 1290), (520, 800)], np.int32)], 255)   # lower string
    cv2.line(m, (640, 696), (1240, 689), 255, 40)                        # arrow
    return cv2.GaussianBlur(m, (0, 0), 7).astype(np.float32) / 255


def pale(im):
    """the arrow has bone feathers in every other shot; here they came out black, like part of his moustache"""
    m = np.zeros(im.shape[:2], np.uint8)
    cv2.fillPoly(m, [np.array([(580, 692), (593, 684), (625, 682), (652, 686), (662, 693), (652, 702), (620, 710), (588, 707), (580, 700)], np.int32)], 255, cv2.LINE_AA)
    m = cv2.GaussianBlur(m, (0, 0), 0.9).astype(np.float32) / 255
    f = im.astype(np.float32); lum = cv2.GaussianBlur(f.mean(2), (0, 0), 0.6)
    yy, xx = np.mgrid[0:im.shape[0], 0:im.shape[1]]
    barb = 0.5 + 0.5 * np.sin((xx + np.abs(yy - 695) * 1.3) * 1.25)                    # barbs sweeping back from the shaft
    v = np.clip(88 + lum * 0.9 + barb * 14 - np.abs(yy - 688) * 1.0, 0, 200)
    v = np.where(np.abs(yy - 695.5) < 2.2, lum * 1.0 + 12, v)                          # the shaft stays dark between the vanes
    bone = v[..., None] / 200 * np.array([150, 176, 192], np.float32)
    return np.clip(f * (1 - m[..., None]) + bone * m[..., None], 0, 255).astype(np.uint8)


def new_draw():
    im = pale(cv2.imread(POSE + '01_draw_gemini.png'))
    im = cv2.warpAffine(im, np.float32([[1, 0, 0.1], [0, 1, -0.6]]), (1280, 1920), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    b = cv2.GaussianBlur(im, (0, 0), 1.4)
    return cv2.addWeighted(im, 1.6, b, -0.6, 0)


def blend(dst, src, m):
    m = m[..., None]
    return np.clip(dst * (1 - m) + src.astype(np.float32) * m, 0, 255).astype(np.uint8)


def make_pick():
    o = cv2.resize(cv2.imread(POSE + 'pick_01_pull_v3.png'), (1280, 1920), interpolation=cv2.INTER_LANCZOS4)
    return blend(o, new_draw(), draw_mask())


def fix_clip(f, dx):
    """f: release-clip frame, 1080x1920; plate point (x, y) sits at (1.01x - 106 + dx, 1.01y - 6.4)"""
    M = np.float32([[1.01, 0, -106 + dx], [0, 1.01, -6.4]])
    s = cv2.warpAffine(new_draw(), M, (1080, 1920)); m = cv2.warpAffine(draw_mask(), M, (1080, 1920))
    ring = (m > 0.05) & (m < 0.4)                                         # match the clip's grade at the join
    gain = (f[ring].mean(0) + 1) / (s[ring].mean(0) + 1)
    return blend(f, np.clip(s * np.clip(gain, 0.8, 1.25), 0, 255), m)


if __name__ == '__main__':
    cv2.imwrite(POSE + 'pick_01_pull_v5.png', make_pick())
