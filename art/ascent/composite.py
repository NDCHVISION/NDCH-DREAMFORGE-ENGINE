"""Put the approved 4:5 slide back, pixel-exact, into its 9:16 outpaint.

The outpaint (ChatGPT) only supplies the world above and below; its middle may have drifted. We find where the
slide sits in the outpaint (ORB features + a similarity fit, refined with ECC), place the finished slide there
unchanged, and feather only the top and bottom seams into the outpaint. Output: plate0N.png, 1080x1920.

usage: python3 composite.py slide.png outpaint.png out.png
"""
import sys, numpy as np, cv2

W, H = 1080, 1920


def locate(slide, op):
    g1 = cv2.cvtColor(slide, cv2.COLOR_BGR2GRAY); g2 = cv2.cvtColor(op, cv2.COLOR_BGR2GRAY)
    orb = cv2.ORB_create(6000)
    k1, d1 = orb.detectAndCompute(g1, None); k2, d2 = orb.detectAndCompute(g2, None)
    m = sorted(cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True).match(d1, d2), key=lambda x: x.distance)[:800]
    p1 = np.float32([k1[x.queryIdx].pt for x in m]); p2 = np.float32([k2[x.trainIdx].pt for x in m])
    A, inl = cv2.estimateAffinePartial2D(p1, p2, method=cv2.RANSAC, ransacReprojThreshold=3.0)
    # refine on the middle band, where the outpaint should match the slide
    try:
        warp = A.astype(np.float32)
        _, warp = cv2.findTransformECC(cv2.warpAffine(g1, np.eye(2, 3, dtype=np.float32), g1.shape[::-1]).astype(np.float32),
                                       g2.astype(np.float32), warp, cv2.MOTION_AFFINE,
                                       (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 80, 1e-5), None, 5)
        A = warp
    except cv2.error:
        pass
    return A, int(inl.sum())


def main(slide_p, op_p, out_p):
    slide = cv2.imread(slide_p); op = cv2.imread(op_p)
    op = cv2.resize(op, (W, round(op.shape[0] * W / op.shape[1])), interpolation=cv2.INTER_LANCZOS4)
    A, n_in = locate(slide, op)
    s = float(np.sqrt(abs(np.linalg.det(A[:, :2]))))
    # place the slide with the fitted scale/offset, then bring the whole canvas to exactly 1080 wide
    canvas_scale = 1.0 / s                       # so the slide lands at its native 1080 px width
    big = cv2.resize(op, None, fx=canvas_scale, fy=canvas_scale, interpolation=cv2.INTER_LANCZOS4)
    ox = A[0, 2] * canvas_scale; oy = A[1, 2] * canvas_scale
    x0, y0 = int(round(ox)), int(round(oy))
    h = slide.shape[0]
    # vertical frame: centre the slide; if the outpaint is short, stretch its bands to fill 1920
    top_need = (H - h) // 2
    top = big[max(0, y0 - top_need):y0, max(0, x0):max(0, x0) + W]
    bot = big[y0 + h:y0 + h + (H - h - top_need), max(0, x0):max(0, x0) + W]
    def fit(band, rows):
        if band.shape[0] < 2 or band.shape[1] < W:
            band = cv2.resize(band if band.size else slide[:2], (W, max(2, band.shape[0])))
        return cv2.resize(band, (W, rows), interpolation=cv2.INTER_CUBIC) if band.shape[0] != rows else band
    top = fit(top, top_need); bot = fit(bot, H - h - top_need)
    out = np.vstack([top, slide, bot]).astype(np.float32)
    out[top_need:top_need + h] = slide            # the approved slide, untouched...
    # ...except its outer 64 px, which fade into the outpaint's own continuation so no seam shows
    band = 64
    for k in range(band):
        w = 0.5 * (1 + np.cos(np.pi * k / band))
        yt, yb = top_need + k, top_need + h - 1 - k
        rt = big[y0 + k, max(0, x0):max(0, x0) + W].astype(np.float32)
        rb = big[y0 + h - 1 - k, max(0, x0):max(0, x0) + W].astype(np.float32)
        if rt.shape[0] == W: out[yt] = slide[k] * (1 - w) + rt * w
        if rb.shape[0] == W: out[yb] = slide[h - 1 - k] * (1 - w) + rb * w
    cv2.imwrite(out_p, np.clip(out, 0, 255).astype(np.uint8))
    print(f'{out_p}: inliers {n_in}, outpaint scale vs slide {s:.3f}, offset ({ox:.0f}, {oy:.0f}), slide rows {top_need}-{top_need + h}')


if __name__ == '__main__':
    main(*sys.argv[1:4])
