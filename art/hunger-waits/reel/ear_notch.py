"""004 shot 3: the free-lane take heals the wolf's notched left ear after a few frames.
Keep the notch: press a V into the ear's own outline (a local downward warp), following the ear as it turns.
python3 ear_notch.py c30/hw_03_ear_take1.mp4 c30/hw_03_ear_notched.mp4"""
import sys, subprocess, cv2, numpy as np
src, out = sys.argv[1], sys.argv[2]
cap = cv2.VideoCapture(src); fr = []
while True:
    ok, im = cap.read()
    if not ok: break
    fr.append(im)
H, W = fr[0].shape[:2]
KX = [0, 6, 12, 20, 30, 50, 80, 148]                 # notch x on the 1080x1920 frame, hand-keyed
VX = [838, 828, 812, 806, 766, 726, 704, 704]
BASE = [385, 388, 392, 402, 401, 394, 388, 388]     # the ear outline at the notch, and its slope
SLOPE = [0.4, 0.5, 0.75, 1.0, 0.75, 0.5, 0.55, 0.55]
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
res = []
for i, f in enumerate(fr):
    x0 = np.interp(i, KX, VX); d = 52 * np.interp(i, [0, 3, 11], [0, 0.35, 1])
    u = (xx - x0 - (yy - 380) * 0.18) / 24.0          # the V leans with the ear edge
    v = np.clip(1 - np.abs(u), 0, 1) ** 0.8
    fall = np.clip(1 - np.abs(yy - 390) / 130, 0, 1)
    fall = fall * fall * (3 - 2 * fall)
    my = (yy - d * v * fall).astype(np.float32)
    w = cv2.remap(f, xx.astype(np.float32), my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT).astype(np.float32)
    # sky is never warped (flakes would smear): above the outline keep the frame, inside the cut show dark sky
    edge = np.interp(i, KX, BASE) + np.interp(i, KX, SLOPE) * (xx - x0) - 9
    ear = np.clip((my - edge) / 5 + 0.5, 0, 1)[..., None]             # 1 where the source pixel is ear
    dark = np.median(f[300:372, int(x0) - 60:int(x0) + 160].reshape(-1, 3), axis=0).astype(np.float32) * np.ones((H, W, 1), np.float32)
    above = np.clip((edge - yy) / 6 + 0.5, 0, 1)[..., None]
    sky = f * above + dark * (1 - above)
    a = np.interp(i, [0, 4], [0, 1])
    zone = (np.clip(1 - np.abs(u) * 0.8, 0, 1) > 0).astype(np.float32); zone = cv2.GaussianBlur(zone, (0, 0), 2)[..., None]
    zone = zone * (fall > 0)[..., None] * a
    mix = w * ear + sky * (1 - ear)
    res.append((w * (1 - zone) + mix * zone).clip(0, 255).astype(np.uint8))
pr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '30', '-i', '-',
                       '-c:v', 'libx264', '-crf', '12', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
for r in res: pr.stdin.write(r.tobytes())
pr.stdin.close(); pr.wait()
