# Pickup, THE RECALL S7 slide IV (Dec 27, 2026): the owner saw the crow take the feather but not carry it.
# Free take 2 plucks cleanly but lets the feather drift. From frame 13 this erases the loose feather (pale pixels
# that differ from a clean plate, below the crow) and draws the same feather, cut from frame 28, hanging from the
# beak at hand-marked beak positions (every 4th frame, interpolated). Bright wing pixels in front hide it.
import cv2, numpy as np
F = lambda n: cv2.imread(f'f/{n+1:03d}.png').astype(np.float32)
N = 81
# clean background for the left side: last frame, with the feather's late resting place taken from frame 13
plate = F(80); f13 = F(13)
plate[190:320, 0:125] = f13[190:320, 0:125]
# feather sprite from frame 28 (isolated, flat on dark sky); alpha from its difference to the plate
src = F(28); y0, y1, x0, x1 = 228, 300, 10, 150
crop = src[y0:y1, x0:x1]; bg = plate[y0:y1, x0:x1]
d = np.abs(crop - bg).mean(2)
hsv = cv2.cvtColor(crop.astype(np.uint8), cv2.COLOR_BGR2HSV).astype(np.float32)
a = np.clip((d - 18) / 30, 0, 1) * (hsv[..., 1] < 120)
a = cv2.GaussianBlur(a, (3, 3), 0)
ys, xs = np.nonzero(a > 0.3)
# quill = the lower-right end of the feather
qi = np.argmax(xs + ys); qx, qy = xs[qi], ys[qi]
spr = np.dstack([crop, a]); spr = spr[::-1]  # flip: tip trails left and down
qy = spr.shape[0] - 1 - qy
cv2.imwrite('/tmp/wt/sprite.png', np.clip(np.dstack([crop, a * 255])[::-1], 0, 255).astype(np.uint8))
KEY = {16: (283, 224), 20: (318, 213), 24: (360, 195), 28: (401, 180), 32: (444, 166), 36: (487, 156), 40: (531, 141), 44: (575, 135), 48: (620, 128), 52: (665, 122)}
ks = sorted(KEY)
def grip(n):
    for a_, b_ in zip(ks, ks[1:]):
        if a_ <= n <= b_:
            t = (n - a_) / (b_ - a_); return np.array(KEY[a_]) * (1 - t) + np.array(KEY[b_]) * t
    return None
START = 13; LIFT = 17  # feather leaves the spider's back at START, sits in the beak from LIFT
base = np.array([150.0, 268.0])  # where the quill meets the spider's back
def place(fr, n):
    if n < START: return fr
    # erase the loose feather on the left side (pale pixels that differ from the clean plate)
    reg = (slice(188, 320), slice(0, 200))
    f = fr[reg]; p = plate[reg]
    hv = cv2.cvtColor(np.clip(f, 0, 255).astype(np.uint8), cv2.COLOR_BGR2HSV)
    m = ((np.abs(f - p).mean(2) > 22) & (hv[..., 1] < 130) & (hv[..., 2] > 80)).astype(np.uint8)
    k, lab, st, _ = cv2.connectedComponentsWithStats(m)
    keep = np.zeros_like(m)
    for i in range(1, k):
        if st[i, cv2.CC_STAT_AREA] >= 25: keep[lab == i] = 1
    m = cv2.dilate(keep, np.ones((9, 9), np.uint8))
    m = cv2.GaussianBlur(m.astype(np.float32), (9, 9), 0)[..., None]
    fr[reg] = f * (1 - m) + p * m
    # where the quill goes and the feather's angle
    if n < LIFT:
        t = (n - START + 1) / (LIFT - START + 1); g = grip(16)
        q = base * (1 - t) + g * t; ang = 80 * (1 - t) + 38 * t
    else:
        g = grip(n)
        if g is None: return fr
        q = g + np.array([-4.0, 2.0]); ang = 38 + 7 * np.sin(n * 0.8)
    h, w = spr.shape[:2]
    M = cv2.getRotationMatrix2D((float(qx), float(qy)), ang, 0.92)
    M[0, 2] += q[0] - qx; M[1, 2] += q[1] - qy
    H, W = fr.shape[:2]
    rgb = cv2.warpAffine(np.ascontiguousarray(spr[..., :3]), M, (W, H), flags=cv2.INTER_LINEAR)
    al = cv2.warpAffine(np.ascontiguousarray(spr[..., 3]), M, (W, H), flags=cv2.INTER_LINEAR)
    lum = cv2.cvtColor(np.clip(fr, 0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)
    al = al * np.clip((110 - lum) / 40, 0, 1)  # bright wing in front hides it
    al = al[..., None]
    return fr * (1 - al) + rgb * al
w = cv2.VideoWriter('fixed_take2.mp4', cv2.VideoWriter_fourcc(*'mp4v'), 16, (560, 832))
out = []
for n in range(N):
    fr = place(F(n), n); fr = np.clip(fr, 0, 255).astype(np.uint8); out.append(fr)
    cv2.imwrite(f'o_{n:03d}.png', fr)
print('ok')
