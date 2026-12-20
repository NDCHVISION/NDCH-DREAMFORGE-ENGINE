"""Flatten an AI illustration to exact spot inks and trace each ink to vector paths.

vectorize(src, inks, scale) -> (width, height, [(hex, path_d), ...])
inks: list of (out_hex or None, [sample hex, ...]); None = background/knockout (not traced).
"""
import cv2
import numpy as np
import potrace


def _lab(hexes):
    rgb = np.array([[int(h[i:i + 2], 16) for i in (5, 3, 1)] for h in hexes], np.uint8)  # BGR
    return cv2.cvtColor(rgb[None], cv2.COLOR_BGR2LAB)[0].astype(np.float32)


def _path_d(plist, s):
    out = []
    for curve in plist:
        x, y = curve.start_point.x, curve.start_point.y
        d = [f"M{x*s:.2f} {y*s:.2f}"]
        for seg in curve.segments:
            if seg.is_corner:
                cx, cy = seg.c.x, seg.c.y
                ex, ey = seg.end_point.x, seg.end_point.y
                d.append(f"L{cx*s:.2f} {cy*s:.2f}L{ex*s:.2f} {ey*s:.2f}")
            else:
                a, b, c, e, f, g = seg.c1.x, seg.c1.y, seg.c2.x, seg.c2.y, seg.end_point.x, seg.end_point.y
                d.append(f"C{a*s:.2f} {b*s:.2f} {c*s:.2f} {e*s:.2f} {f*s:.2f} {g*s:.2f}")
        d.append("Z")
        out.append("".join(d))
    return "".join(out)


def vectorize(src, inks, up=2, smooth=5, grow=1, turd=12, thicken=None):
    im = cv2.imread(src)
    h, w = im.shape[:2]
    im = cv2.resize(im, (w * up, h * up), interpolation=cv2.INTER_CUBIC)
    lab = cv2.cvtColor(im, cv2.COLOR_BGR2LAB).astype(np.float32)
    samples, owner = [], []
    for k, (_, hexes) in enumerate(inks):
        for hx in hexes:
            samples.append(hx)
            owner.append(k)
    S = _lab(samples)
    best = np.full(lab.shape[:2], np.inf, np.float32)
    label = np.zeros(lab.shape[:2], np.uint8)
    for s, k in zip(S, owner):
        d = ((lab - s) ** 2).sum(-1)
        sel = d < best
        best[sel] = d[sel]
        label[sel] = k
    label = cv2.medianBlur(label, smooth)  # kill anti-alias fringe and speckle
    layers = []
    thicken = thicken or {}
    for k, (out_hex, _) in enumerate(inks):
        if out_hex is None:
            continue
        m = (label == k).astype(np.uint8)
        r = grow + thicken.get(out_hex, 0)
        if r:
            m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1)))
        plist = potrace.Bitmap(m == 0).trace(turdsize=turd, alphamax=1.0, opticurve=True,
                                                     opttolerance=0.2)
        layers.append((out_hex, _path_d(plist, 1.0 / up)))
    return w, h, layers, label
