#!/usr/bin/env python3
"""Code-drawn sound rings for 036 SOUNDING (engine NDCH_042). Needs: pip install torch (cpu) transformers opencv-python.

A sound from a point travels outward in 3D; a thin band of gold light lights the rock where the
wavefront is now, shaded by how the surface faces the source, and leaves a fading afterglow.
Everything else stays near-black. Depth comes from Depth Anything V2 (small) on the plate.

    python3 ring_light.py plate.png out.mp4 --source 0.5,0.62 --events 0.2,1.6,2.4 --seconds 5
    python3 ring_light.py plate.png out.png --source 0.5,0.62 --snap 0.9      # one still at t=0.9 s
"""
import argparse, subprocess as sp
import numpy as np, cv2

GOLD = np.array([79, 169, 198], np.float32) / 255  # #C6A94F in BGR
BONE = np.array([235, 242, 245], np.float32) / 255
ELEV = 1.0
HORIZON = 0.56
CRIMSON = np.array([60, 20, 220], np.float32) / 255


def depth_map(img_bgr):
    import torch
    from transformers import pipeline
    from PIL import Image
    pipe = pipeline('depth-estimation', model='depth-anything/Depth-Anything-V2-Small-hf', device='cpu')
    rgb = Image.fromarray(cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB))
    with torch.no_grad():
        d = np.array(pipe(rgb)['predicted_depth'], np.float32)
    d = cv2.resize(d, (img_bgr.shape[1], img_bgr.shape[0]), interpolation=cv2.INTER_CUBIC)
    d = (d - d.min()) / (d.max() - d.min() + 1e-6)          # relative inverse depth, 1 = near
    d = cv2.bilateralFilter(d, 9, 0.05, 7)
    d = cv2.GaussianBlur(d, (0, 0), 2.0)
    return d


def geometry(disp, fov_deg=55.0):
    h, w = disp.shape
    z = 1.0 / (0.08 + disp)                                  # metric-ish depth, near ~1, far ~12
    f = 0.5 * h / np.tan(np.radians(fov_deg) / 2)
    ys, xs = np.mgrid[0:h, 0:w].astype(np.float32)
    X = (xs - w / 2) / f * z
    Y = (ys - h / 2) / f * z
    P = np.dstack([X, Y, z]).astype(np.float32)
    # normals from the point cloud
    dx = cv2.Sobel(P, cv2.CV_32F, 1, 0, ksize=5)
    dy = cv2.Sobel(P, cv2.CV_32F, 0, 1, ksize=5)
    n = np.cross(dx, dy)
    n /= np.linalg.norm(n, axis=2, keepdims=True) + 1e-6
    n[n[..., 2] > 0] *= -1                                   # face the camera
    return P, n


def render(plate, P, n, src_px, t, events, speed, width, decay, base_dark, crimson_mask=None):
    h, w = plate.shape[:2]
    S = P[int(src_px[1] * (h - 1)), int(src_px[0] * (w - 1))].copy()
    S[1] -= ELEV * max(S[2], 1.0) * 0.35                     # the click comes from head height, not the floor
    V = S[None, None, :] - P
    D = np.linalg.norm(V, axis=2)
    facing_w = 0.3 + 0.7 * np.clip(np.sum(n * (V / (D[..., None] + 1e-6)), axis=2), 0, 1) ** 0.6
    g = cv2.cvtColor(plate, cv2.COLOR_BGR2GRAY)
    g = cv2.createCLAHE(clipLimit=4.0, tileGridSize=(8, 8)).apply(cv2.convertScaleAbs(g, alpha=4.0, beta=6))
    detail = np.clip(0.22 + 0.95 * (g.astype(np.float32) / 255) ** 1.1, 0, 1)  # rock texture the light reveals
    light = np.zeros((h, w), np.float32)
    glow = np.zeros((h, w), np.float32)
    # floor: an analytic ground plane under the horizon, so rings stay true ellipses on wet stone
    ys, xs = np.mgrid[0:h, 0:w].astype(np.float32)
    hy = HORIZON * h
    below = np.clip((ys - hy) / (0.08 * h), 0, 1)
    gz = (0.55 * h) / np.maximum(ys - hy, 2.0)               # ground distance from camera
    gx = (xs - w / 2) / (0.55 * h) * gz
    sy = src_px[1] * h
    sz = (0.55 * h) / max(sy - hy, 2.0); sx = (src_px[0] * w - w / 2) / (0.55 * h) * sz
    Dg = np.sqrt((gx - sx) ** 2 + (gz - sz) ** 2 + 0.35 ** 2)
    floor = below * np.clip(1 - np.abs(np.minimum(P[..., 2], 30) - gz) / (1.2 * gz + 1e-6), 0.35, 1)
    for e in events:
        age = t - e
        if age < 0:
            continue
        r = speed * age ** 0.85
        wd = width * (0.35 + 0.22 * P[..., 2]) * (1 + 0.3 * age)   # thin on screen at every depth
        bw = np.exp(-((D - r) / wd) ** 2)
        wg = width * (0.35 + 0.22 * gz) * (1 + 0.3 * age)
        bg = np.exp(-((Dg - r) / wg) ** 2)
        band = floor * bg + (1 - floor) * bw
        Dm = floor * Dg + (1 - floor) * D
        fade = np.exp(-age / decay) / (1 + 0.15 * Dm)
        light += band * fade
        # afterglow: where the front has already passed, a dim residue that dies faster
        passed = (Dm < r).astype(np.float32) * np.exp(-(r - Dm) / (4.0 * wd))
        glow += passed * fade * 0.07
    facing = floor * 0.9 + (1 - floor) * facing_w
    L = np.clip((light + glow) * facing, 0, 1.6)[..., None]
    plate_f = plate.astype(np.float32) / 255
    base = plate_f * base_dark                               # never full black
    tint = GOLD if crimson_mask is None else GOLD * (1 - crimson_mask[..., None]) + CRIMSON * crimson_mask[..., None]
    lit = detail[..., None] * (0.75 * tint + 0.25 * BONE) * 3.2
    out = base + lit * L
    # bloom on the bright band only, at quarter size
    small = cv2.resize(np.clip(lit * L - 0.25, 0, 1), (w // 4, h // 4))
    bloom = cv2.resize(cv2.GaussianBlur(small, (0, 0), 6), (w, h))
    out += 0.55 * bloom * tint
    return np.clip(out * 255, 0, 255).astype(np.uint8)


def main():
    a = argparse.ArgumentParser()
    a.add_argument('plate'); a.add_argument('out')
    a.add_argument('--source', default='0.5,0.6', help='x,y of the sound in 0-1 frame units')
    a.add_argument('--events', default='0.2', help='seconds at which sounds fire')
    a.add_argument('--seconds', type=float, default=5.0)
    a.add_argument('--fps', type=int, default=24)
    a.add_argument('--speed', type=float, default=1.3, help='ring radius growth, depth units per second')
    a.add_argument('--width', type=float, default=0.06)
    a.add_argument('--decay', type=float, default=1.6)
    a.add_argument('--dark', type=float, default=0.07)
    a.add_argument('--snap', type=lambda v: [float(x) for x in v.split(',')])
    a.add_argument('--size', default='1080x1920')
    o = a.parse_args()
    W, H = map(int, o.size.split('x'))
    img = cv2.imread(o.plate)
    s = max(W / img.shape[1], H / img.shape[0])
    img = cv2.resize(img, (round(img.shape[1] * s), round(img.shape[0] * s)), interpolation=cv2.INTER_LANCZOS4)
    y0, x0 = (img.shape[0] - H) // 2, (img.shape[1] - W) // 2
    img = img[y0:y0 + H, x0:x0 + W]
    disp = depth_map(img)
    P, n = geometry(disp)
    src = tuple(map(float, o.source.split(',')))
    ev = [float(x) for x in o.events.split(',')]
    if o.snap is not None:
        for k, t in enumerate(o.snap):
            dest = o.out if len(o.snap) == 1 else o.out.replace('.png', f'_{k}.png')
            cv2.imwrite(dest, render(img, P, n, src, t, ev, o.speed, o.width, o.decay, o.dark))
        return
    ff = sp.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}',
                   '-framerate', str(o.fps), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16',
                   '-pix_fmt', 'yuv420p', '-movflags', '+faststart', o.out], stdin=sp.PIPE)
    for i in range(int(o.seconds * o.fps)):
        ff.stdin.write(render(img, P, n, src, i / o.fps, ev, o.speed, o.width, o.decay, o.dark).tobytes())
    ff.stdin.close(); ff.wait()


if __name__ == '__main__':
    main()
