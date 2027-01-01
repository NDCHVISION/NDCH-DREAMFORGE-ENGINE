"""Generated motion on the S2 plates: the take is laid over the full-resolution plate only where it moves.
CLIPS[slide index] = (file, clock, sky) : clock(seconds into slide, slide length) -> take frame (float)."""
import cv2, numpy as np
import tree
PW, PH = 1242, 2208
def lin(pts):
    xs, ys = zip(*pts); return lambda s, d: float(np.interp(s, xs, ys))
# seconds into the slide -> take frame; render.py drops the camera on the same clock, so the fall reads bigger than the take
FALL = [(0, 6), (.3, 7), (.65, 12.4), (1.4, 12), (2.8, 7), (3.25, 7), (3.6, 12.4), (5.0, 12), (8.2, 7), (9.2, 6)]
def fall_amount(s): return (float(np.interp(s, *zip(*FALL))) - 6) / 6.4
DROP = [(0, 0), (.3, 0), (.65, 1), (1.4, .4), (2.8, 0), (3.25, 0), (3.6, 1), (4.6, .35), (8.2, 0)]
def drop(s): return float(np.interp(s, *zip(*DROP)))
def words(s, d): return min(80.0, 80.0 * s / d)
# FALL: only frames 6..17 of the take are sound (the pot comes loose after that). Down, back up, down again: the line itself.
CLIPS = {
 3: ('recall_s2_04_take1.mp4', None, None),           # IV is no longer a take: see tree.py
 4: ('recall_s2_05_take1.mp4', None, None),           # nor is V: see tree.py
 6: ('recall_s2_07_take1.mp4', words, None),
 7: ('recall_s2_08_take2.mp4', words, 'rim'),
 8: ('recall_s2_09_take1.mp4', lin([(0, 0), (1.2, 17), (6.6, 44)]), None)}
_c = {}
def _load(i):
    if i not in _c:
        cap = cv2.VideoCapture('clips_in/' + CLIPS[i][0]); fr = []
        while True:
            ok, im = cap.read()
            if not ok: break
            fr.append(im)
        if i == 7:                                 # SUMMIT: frames 26..38 grow a stray flame on the rim; bridge them from the clean ends
            g = {}; two = [fr[25], fr[39]]
            for k in range(26, 39): fr[k] = np.clip(_inter(two, (k - 25) / 14, g), 0, 255).astype(np.uint8)
        plate = cv2.imread('plates/plate04_pot.png' if i == 3 else f'plates/plate{i + 1:02d}.png').astype(np.float32)   # IV: the pot is tied in front of him
        f0 = fr[0].astype(np.float32)
        tone = cv2.GaussianBlur(cv2.resize(plate, (480, 832), interpolation=cv2.INTER_AREA) - f0, (0, 0), 25)
        _c[i] = (fr, plate, f0, tone, {})
    return _c[i]
def _inter(fr, x, flows):
    a = int(np.floor(x)); b = min(a + 1, len(fr) - 1); w = x - a
    if w < .04 or a == b: return fr[a].astype(np.float32)
    if a not in flows:
        d = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
        g0, g1 = (cv2.cvtColor(fr[k], cv2.COLOR_BGR2GRAY) for k in (a, b))
        flows.clear(); flows[a] = (d.calc(g0, g1, None), d.calc(g1, g0, None))
    f, r = flows[a]; h, wd = f.shape[:2]; Y, X = np.mgrid[0:h, 0:wd].astype(np.float32)
    A = cv2.remap(fr[a], X - f[..., 0] * w, Y - f[..., 1] * w, cv2.INTER_CUBIC, borderMode=1)
    B = cv2.remap(fr[b], X - r[..., 0] * (1 - w), Y - r[..., 1] * (1 - w), cv2.INTER_CUBIC, borderMode=1)
    return A.astype(np.float32) * (1 - w) + B.astype(np.float32) * w
def plate_at(i, s, d):
    if i in (3, 4): return tree.scene(s + (tree.V0 if i == 4 else 0))      # IV and V are one scene in code
    fr, plate, f0, tone, flows = _load(i)
    x = min(max(CLIPS[i][1](max(s, 0), d), 0), len(fr) - 1)
    u = _inter(fr, x, flows)
    df = cv2.GaussianBlur(np.abs(u - f0).mean(2), (0, 0), 3.5)
    m = np.clip((df - 5) / 10, 0, 1)
    if CLIPS[i][2] == 'rim':                      # SUMMIT: nothing may move above the pot's rim (a stray shape flew off it)
        Y, X = np.mgrid[0:832, 0:480].astype(np.float32)
        k = x / 80; xr = 193 + 30 * k                      # the pot's right shoulder leans right as he bows
        m = m * np.clip((Y - 207) / 5, 0, 1) * np.maximum(np.clip((xr + 6 - X) / 6, 0, 1), np.clip((Y - 260) / 6, 0, 1))
    if i == 3: m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (19, 19)))
    if i == 4:                                     # FALL: take whole limbs, never patches of them, and hold his gold down
        m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (17, 17)))
        lum = u.mean(2, keepdims=True); k = fall_amount(s)
        u = u * (1 - 0.30 * k * np.clip((lum - 90) / 90, 0, 1))
    m = cv2.GaussianBlur(m, (0, 0), 1.6)
    U = cv2.resize(u + tone, (PW, PH), interpolation=cv2.INTER_CUBIC)
    U = U + 0.7 * (U - cv2.GaussianBlur(U, (0, 0), 2.6))
    M = cv2.resize(m, (PW, PH), interpolation=cv2.INTER_LINEAR)[..., None]
    return np.clip(plate * (1 - M) + U * M, 0, 255).astype(np.float32)
