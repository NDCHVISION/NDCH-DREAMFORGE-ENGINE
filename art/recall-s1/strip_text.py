"""THE RECALL S1: take the baked-in lettering (header, line, NDCH wordmark) off the ten plates so the v2 template can
set the type in frame space, word by word. Bright thin strokes inside the two text bands are found with a top-hat,
grown a little, and filled by LaMa (big-lama ONNX) in 512 px tiles at native resolution.

usage: python3 strip_text.py SRC_PLATES_DIR OUT_DIR
"""
import sys, os, cv2, numpy as np, onnxruntime as ort

SRC, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
sess = ort.InferenceSession('/home/claude/models/lama_fp32.onnx')
BANDS = [(400, 560), (1240, 1560)]        # plate rows holding the header and the line + wordmark


def lama_tile(img, mask):
    a = img[:, :, ::-1].astype(np.float32) / 255
    b = (mask > 0).astype(np.float32)
    o = sess.run(None, {'image': a.transpose(2, 0, 1)[None], 'mask': b[None, None]})[0][0].transpose(1, 2, 0)
    o = o if o.max() > 2 else o * 255
    return np.clip(o, 0, 255).astype(np.uint8)[:, :, ::-1]


for n in range(1, 11):
    im = cv2.imread(f'{SRC}/plate{n:02d}.png')
    H, W = im.shape[:2]
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    th = cv2.morphologyEx(g, cv2.MORPH_TOPHAT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25)))
    m = np.zeros_like(g)
    for y0, y1 in BANDS:
        m[y0:y1] = (th[y0:y1] > 28).astype(np.uint8) * 255
    # keep letter-sized marks only: drop long thin threads (the vertical gold thread crosses the bands)
    k = cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (1, 40)))
    m = cv2.subtract(m, cv2.dilate(k, np.ones((3, 3), np.uint8)))
    m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11)))
    out = im.copy()
    for y0, y1 in BANDS:
        cy = (y0 + y1) // 2; ty = max(0, min(H - 512, cy - 256))
        for tx in list(range(0, W - 512, 380)) + [W - 512]:
            mm = m[ty:ty + 512, tx:tx + 512]
            if mm.max() == 0: continue
            fill = lama_tile(out[ty:ty + 512, tx:tx + 512], mm)
            soft = cv2.GaussianBlur((mm > 0).astype(np.float32), (0, 0), 2)[..., None]
            out[ty:ty + 512, tx:tx + 512] = (out[ty:ty + 512, tx:tx + 512] * (1 - soft) + fill * soft).astype(np.uint8)
    cv2.imwrite(f'{OUT}/plate{n:02d}.png', out)
    cv2.imwrite(f'{OUT}/mask{n:02d}.png', m)
    print(n, int((m > 0).sum()))
