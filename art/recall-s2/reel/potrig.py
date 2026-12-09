"""Cut each hanging pot (and the threads it hangs from) out of its plate, and rebuild the bark behind it with LaMa.
Writes plates/potNN.png (BGRA sprite, plate size) and plates/cleanNN.png + plates/cdepthNN.npy (pot removed)."""
import cv2, numpy as np, onnxruntime as ort, sys, math
AL, AT, AS = 81, 294, 1080 / 1024
def A(x, y): return AL + x * AS, AT + y * AS
# slide: (pivot art px, pot box in plate px x0,y0,x1,y1)
RIGS = {4: ((512, 528), (508, 1058, 792, 1384), ((650, 1222), (132, 152))),
        5: ((598, 640), (680, 1122, 1006, 1518), ((848, 1326), (152, 186))),
        7: ((775, 385), (788, 896, 1064, 1208), ((930, 1052), (132, 144)))}
LAMA = '/home/claude/models/lama_fp32.onnx'

def thread_mask(im, piv, box):
    """bright thin strands inside the triangle from the pivot to the pot's top edge"""
    x0, y0, x1, y1 = box
    tri = np.zeros(im.shape[:2], np.uint8)
    pts = np.array([[piv[0] - 18, piv[1] - 14], [piv[0] + 18, piv[1] - 14], [x1 - 20, y0 + 60], [x0 + 20, y0 + 60]], np.int32)
    cv2.fillConvexPoly(tri, pts, 255)
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    th = cv2.morphologyEx(g, cv2.MORPH_TOPHAT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11)))
    m = ((th > 18) & (tri > 0)).astype(np.uint8) * 255
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    keep = np.zeros_like(m)
    for j in range(1, n):
        if st[j, cv2.CC_STAT_HEIGHT] > 60: keep[lab == j] = 255          # strands are long; specks are not
    return cv2.dilate(keep, np.ones((3, 3), np.uint8))

def pot_mask(im, box, ell, core=True):
    """GrabCut seeded with the pot's own ellipse: the core is pot for sure, the rim is probably pot"""
    x0, y0, x1, y1 = box; (cx, cy), (ax, ay) = ell
    x0, y0, x1, y1 = x0 - 45, y0 - 45, x1 + 45, y1 + 45            # room for the rim's glow
    m = np.full(im.shape[:2], cv2.GC_BGD, np.uint8)
    m[y0:y1, x0:x1] = cv2.GC_PR_BGD
    cv2.ellipse(m, (cx, cy), (int(ax * 0.97), int(ay * 0.97)), 0, 0, 360, cv2.GC_PR_FGD, -1)
    cv2.ellipse(m, (cx, cy), (int(ax * 0.8), int(ay * 0.8)), 0, 0, 360, cv2.GC_FGD, -1)
    bg, fg = np.zeros((1, 65)), np.zeros((1, 65))
    cv2.grabCut(im, m, None, bg, fg, 6, cv2.GC_INIT_WITH_MASK)
    k = np.where((m == 1) | (m == 3), 255, 0).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(k)
    if n > 1:
        big = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]); k = np.where(lab == big, 255, 0).astype(np.uint8)
    k = cv2.morphologyEx(k, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))
    cs, _ = cv2.findContours(k, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    out = np.zeros_like(k); cv2.drawContours(out, cs, -1, 255, -1)
    # clip stray bark with an ellipse fitted to the pot's own tilt (a fixed upright ellipse cut the rim off)
    fit = out
    if core:                                       # bark chunks stuck to the pot: fit to the part inside the seed ellipse
        seed = np.zeros_like(k); cv2.ellipse(seed, (cx, cy), (ax, ay), 0, 0, 360, 255, -1)
        fit = cv2.bitwise_and(out, seed)
    fc, _ = cv2.findContours(fit, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    (ex, ey), (ew, eh), ang = cv2.fitEllipse(max(fc, key=cv2.contourArea))
    lim = np.zeros_like(k)
    cv2.ellipse(lim, ((ex, ey), (ew * 1.12, eh * 1.12), ang), 255, -1)
    return cv2.bitwise_and(out, lim)

def lama(img, hole, box, pad=140):
    sess = ort.InferenceSession(LAMA)
    x0, y0, x1, y1 = box
    cx0, cy0 = max(0, x0 - pad), max(0, y0 - pad); cx1, cy1 = min(img.shape[1], x1 + pad), min(img.shape[0], y1 + pad)
    crop = img[cy0:cy1, cx0:cx1]; hm = hole[cy0:cy1, cx0:cx1]
    h, w = crop.shape[:2]
    a = cv2.resize(crop, (512, 512), interpolation=cv2.INTER_AREA)[:, :, ::-1].astype(np.float32) / 255
    b = (cv2.resize(hm, (512, 512), interpolation=cv2.INTER_NEAREST) > 0).astype(np.float32)
    o = sess.run(None, {'image': a.transpose(2, 0, 1)[None], 'mask': b[None, None]})[0][0]
    o = o.transpose(1, 2, 0); o = o if o.max() > 2 else o * 255
    o = cv2.resize(np.clip(o, 0, 255).astype(np.uint8)[:, :, ::-1], (w, h), interpolation=cv2.INTER_CUBIC)
    soft = cv2.GaussianBlur((hm > 0).astype(np.float32), (0, 0), 3)[..., None]
    out = img.copy().astype(np.float32)
    out[cy0:cy1, cx0:cx1] = crop * (1 - soft) + o * soft
    return out.astype(np.uint8)

if __name__ == '__main__':
    for n, (pv, box, ell) in RIGS.items():
        im = cv2.imread(f'plates/plate{n:02d}.png')
        piv = tuple(int(v) for v in A(*pv))
        pm = pot_mask(im, box, ell, core=(n != 5))
        pm = cv2.erode(pm, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))   # leave the baked bark shadow behind
        tm = thread_mask(im, piv, box)
        m = cv2.max(pm, tm)
        a = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 1.0)
        spr = np.dstack([im, (a * 255).astype(np.uint8)])
        cv2.imwrite(f'plates/pot{n:02d}.png', spr)
        hole = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (35, 35)))   # generous: no trace of the rim left behind
        clean = lama(im, hole, box)
        cv2.imwrite(f'plates/clean{n:02d}.png', clean)
        D = np.load(f'plates/pdepth{n:02d}.npy').astype(np.float32)
        Dc = cv2.inpaint((np.clip(D, 0, 1) * 255).astype(np.uint8), hole, 15, cv2.INPAINT_TELEA).astype(np.float32) / 255
        np.save(f'plates/cdepth{n:02d}.npy', Dc)
        np.save(f'plates/pdmask{n:02d}.npy', a)
        print(n, 'pot px', int((pm > 0).sum()), 'thread px', int((tm > 0).sum()))
