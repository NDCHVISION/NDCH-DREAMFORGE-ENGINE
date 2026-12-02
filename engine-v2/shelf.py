"""Caption shelf: pull bright light (rings, beam) down behind the lyric block so captions keep contrast.
Only pixels brighter than ~0.2 in the band around y=1440 are compressed; dark frames are untouched."""
import sys, numpy as np
W, H = 1080, 1920
src, dst = sys.argv[1], sys.argv[2]
y = np.arange(H, dtype=np.float32)
band = np.exp(-((y - 1445) / 150.0) ** 2)[:, None]
band = np.clip(band * 1.25, 0, 1)
fs = W * H * 3
with open(src, 'rb') as fi, open(dst, 'wb') as fo:
    while True:
        b = fi.read(fs)
        if len(b) < fs: break
        img = np.frombuffer(b, np.uint8).reshape(H, W, 3).astype(np.float32) / 255
        l = img @ np.array([0.2126, 0.7152, 0.0722], np.float32)
        target = np.where(l > 0.20, 0.20 + 0.18 * (l - 0.20), l)
        nl = l + (target - l) * band
        img *= (nl / np.maximum(l, 1e-4))[..., None]
        fo.write((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8).tobytes())
