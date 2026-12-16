#!/usr/bin/env python3
"""Code-drawn sound rings for 036 SOUNDING (engine NDCH_042).

Needs: pip install torch --index-url https://download.pytorch.org/whl/cpu ; pip install transformers opencv-python

A sound from a point travels outward in 3D. A thin band of gold light lights the surface where the
wavefront is now, shaded by how the surface faces the sound, and leaves a short afterglow. The rest
of the frame is darkened to near-black (never full black). Walls and columns use Depth Anything V2
(small, CPU). The floor uses an analytic ground plane below --horizon, because depth models read wet,
mirror-like floors as flat; that keeps floor rings true expanding ellipses.

Rings are listed as events "t:x:y[:crimson][:h]": time in seconds, source in 0-1 frame units, an
optional crimson flag (the ring that finds the drop) and source height h (1.0 head height, 0.2 a boot).

    # still plate, three clicks from one point
    python3 scripts/sound_rings.py plate.png out.mp4 --events 0.15:0.5:0.8,1.5:0.5:0.8,2.8:0.5:0.8 --seconds 5
    # stills for review
    python3 scripts/sound_rings.py plate.png out.png --events 0.15:0.5:0.8 --snap 0.5,1.2
    # moving clip: depth per frame (every --depth-every frames), rings from footfalls
    python3 scripts/sound_rings.py clip.mp4 out.mp4 --horizon 0.48 --events 0.4:0.45:0.86::0.2,1.6:0.55:0.86:c:0.2
"""
import argparse, subprocess as sp
import numpy as np, cv2

GOLD = np.array([79, 169, 198], np.float32) / 255     # #C6A94F in BGR
BONE = np.array([235, 242, 245], np.float32) / 255    # #F5F2EB
CRIMSON = np.array([60, 20, 220], np.float32) / 255   # #DC143C

_PIPE = None
_SEG = None


def person_mask(img_bgr, work=512):
    """Soft 0-1 mask of people (SegFormer-B0, ADE20K class 'person')."""
    global _SEG
    import torch
    from transformers import SegformerForSemanticSegmentation, SegformerImageProcessor
    if _SEG is None:
        name = 'nvidia/segformer-b0-finetuned-ade-512-512'
        _SEG = (SegformerImageProcessor.from_pretrained(name), SegformerForSemanticSegmentation.from_pretrained(name).eval())
    proc, model = _SEG
    h, w = img_bgr.shape[:2]
    rgb = cv2.cvtColor(cv2.resize(img_bgr, (work * w // max(h, w), work * h // max(h, w))), cv2.COLOR_BGR2RGB)
    with torch.no_grad():
        logits = model(**proc(images=rgb, return_tensors='pt')).logits[0]
    m = (logits.argmax(0) == 12).float().numpy().astype(np.float32)
    m = cv2.resize(m, (w, h), interpolation=cv2.INTER_LINEAR)
    m = cv2.dilate(cv2.GaussianBlur(m, (0, 0), 3), np.ones((31, 31), np.uint8))
    return cv2.GaussianBlur(m, (0, 0), 6)


def depth_map(img_bgr, work=518):
    """Relative inverse depth in 0-1 (1 = near), smoothed. Inference at `work` px on the short side."""
    global _PIPE
    import torch
    from transformers import pipeline
    from PIL import Image
    if _PIPE is None:
        _PIPE = pipeline('depth-estimation', model='depth-anything/Depth-Anything-V2-Small-hf', device='cpu')
    h, w = img_bgr.shape[:2]
    s = work / min(h, w)
    small = cv2.resize(img_bgr, (round(w * s), round(h * s)), interpolation=cv2.INTER_AREA)
    with torch.no_grad():
        d = np.array(_PIPE(Image.fromarray(cv2.cvtColor(small, cv2.COLOR_BGR2RGB)))['predicted_depth'], np.float32)
    d = cv2.resize(d, (w, h), interpolation=cv2.INTER_CUBIC)
    d = (d - d.min()) / (d.max() - d.min() + 1e-6)
    d = cv2.bilateralFilter(d, 9, 0.05, 7)
    return cv2.GaussianBlur(d, (0, 0), 2.0)


def geometry(disp, fov_deg=55.0):
    h, w = disp.shape
    z = 1.0 / (0.08 + disp)                                  # metric-ish depth, near ~1, far ~12
    f = 0.5 * h / np.tan(np.radians(fov_deg) / 2)
    ys, xs = np.mgrid[0:h, 0:w].astype(np.float32)
    P = np.dstack([(xs - w / 2) / f * z, (ys - h / 2) / f * z, z]).astype(np.float32)
    dx = cv2.Sobel(P, cv2.CV_32F, 1, 0, ksize=5)
    dy = cv2.Sobel(P, cv2.CV_32F, 0, 1, ksize=5)
    n = np.cross(dx, dy)
    n /= np.linalg.norm(n, axis=2, keepdims=True) + 1e-6
    n[n[..., 2] > 0] *= -1                                   # face the camera
    return P, n


def parse_events(spec):
    ev = []
    for item in spec.split(','):
        f = item.split(':')
        ev.append(dict(t=float(f[0]), x=float(f[1]), y=float(f[2]),
                       crimson=len(f) > 3 and f[3].lower().startswith('c'),
                       h=float(f[4]) if len(f) > 4 and f[4] else 1.0))
    return ev


def render(plate, P, n, t, events, o, pm=None):
    h, w = plate.shape[:2]
    ys, xs = np.mgrid[0:h, 0:w].astype(np.float32)
    hy = o.horizon * h
    k = 0.55 * h
    below = np.clip((ys - hy) / (0.08 * h), 0, 1)
    gz = k / np.maximum(ys - hy, 2.0)                        # ground-plane distance from camera
    gx = (xs - w / 2) / k * gz
    floor = below * np.clip(1 - np.abs(np.minimum(P[..., 2], 30) - gz) / (1.2 * gz + 1e-6), 0.35, 1)

    g = cv2.cvtColor(plate, cv2.COLOR_BGR2GRAY)
    g = cv2.createCLAHE(clipLimit=4.0, tileGridSize=(8, 8)).apply(cv2.convertScaleAbs(g, alpha=4.0, beta=6))
    detail = np.clip(0.22 + 0.95 * (g.astype(np.float32) / 255) ** 1.1, 0, 1)  # rock texture the light reveals

    keep = np.clip((ys - o.mask_top * h) / (0.06 * h), 0, 1)  # rings never light above this line (e.g. hands)
    if pm is not None:
        keep = keep * (1 - 0.85 * pm)                         # people: a faint rim only, the rings pass behind
    gold = np.zeros((h, w), np.float32)
    red = np.zeros((h, w), np.float32)
    for e in events:
        age = t - e['t']
        if age < 0:
            continue
        S = P[int(e['y'] * (h - 1)), int(e['x'] * (w - 1))].copy()
        S[1] -= e['h'] * max(S[2], 1.0) * 0.35               # raise the source off the surface
        V = S[None, None, :] - P
        D = np.linalg.norm(V, axis=2)
        facing_w = 0.3 + 0.7 * np.clip(np.sum(n * (V / (D[..., None] + 1e-6)), axis=2), 0, 1) ** 0.6
        sy = e['y'] * h
        sz = k / max(sy - hy, 2.0)
        sx = (e['x'] * w - w / 2) / k * sz
        Dg = np.sqrt((gx - sx) ** 2 + (gz - sz) ** 2 + (0.35 * e['h']) ** 2)
        r = o.speed * age ** 0.85
        bw = np.exp(-((D - r) / (o.width * (0.35 + 0.22 * P[..., 2]) * (1 + 0.3 * age))) ** 2)
        wg = o.width * (0.35 + 0.22 * gz) * (1 + 0.3 * age)
        bg = np.exp(-((Dg - r) / wg) ** 2)
        band = floor * bg + (1 - floor) * bw
        Dm = floor * Dg + (1 - floor) * D
        fade = np.exp(-age / o.decay) / (1 + 0.15 * Dm)
        passed = (Dm < r).astype(np.float32) * np.exp(-(r - Dm) / (4.0 * wg))
        facing = floor * 0.9 + (1 - floor) * facing_w
        contrib = (band * fade + passed * fade * 0.07) * facing * keep
        (red if e['crimson'] else gold)[:] += contrib

    plate_f = plate.astype(np.float32) / 255
    out = plate_f * o.dark                                   # never full black
    if o.keep_light > 0:                                     # real light sources in the plate (a dawn crack) survive
        lum = cv2.cvtColor(plate, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
        hl = np.clip((lum - 0.5) / 0.3, 0, 1)[..., None] * o.keep_light
        out = out * (1 - hl) + plate_f * hl
    for L, tint in ((gold, GOLD), (red, CRIMSON)):
        if not L.any():
            continue
        L = np.clip(L, 0, 1.6)[..., None]
        lit = detail[..., None] * (0.75 * tint + 0.25 * BONE) * 3.2 * L
        out += lit
        small = cv2.resize(np.clip(lit - 0.25, 0, 1), (w // 4, h // 4))
        out += 0.55 * cv2.resize(cv2.GaussianBlur(small, (0, 0), 6), (w, h)) * tint
    return np.clip(out * 255, 0, 255).astype(np.uint8)


def fit(img, W, H):
    s = max(W / img.shape[1], H / img.shape[0])
    img = cv2.resize(img, (round(img.shape[1] * s), round(img.shape[0] * s)), interpolation=cv2.INTER_LANCZOS4)
    y0, x0 = (img.shape[0] - H) // 2, (img.shape[1] - W) // 2
    return img[y0:y0 + H, x0:x0 + W]


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('src', help='still plate (.png/.jpg/.webp) or clip (.mp4)')
    a.add_argument('out', help='.mp4, or .png with --snap')
    a.add_argument('--events', required=True, help='t:x:y[:crimson][:h],...')
    a.add_argument('--seconds', type=float, default=5.0, help='length for a still plate')
    a.add_argument('--fps', type=int, default=24)
    a.add_argument('--speed', type=float, default=1.3, help='ring radius growth, depth units per second')
    a.add_argument('--width', type=float, default=0.06)
    a.add_argument('--decay', type=float, default=1.6)
    a.add_argument('--dark', type=float, default=0.07, help='how much of the plate survives outside the rings')
    a.add_argument('--horizon', type=float, default=0.56, help='floor horizon, 0-1 from the top')
    a.add_argument('--keep-light', type=float, default=0.0, help='0-1: keep the plate\'s brightest areas (real light sources)')
    a.add_argument('--people', action='store_true', help='keep rings off people (a faint rim only)')
    a.add_argument('--mask-top', type=float, default=0.0, help='no ring light above this line, 0-1 from the top')
    a.add_argument('--depth-every', type=int, default=2, help='clips: recompute depth every N frames')
    a.add_argument('--snap', type=lambda v: [float(x) for x in v.split(',')])
    a.add_argument('--size', default='1080x1920')
    o = a.parse_args()
    W, H = map(int, o.size.split('x'))
    ev = parse_events(o.events)
    is_clip = o.src.lower().endswith(('.mp4', '.mov', '.mkv', '.webm'))

    if not is_clip:
        img = fit(cv2.imread(o.src), W, H)
        P, n = geometry(depth_map(img))
        PM = person_mask(img) if o.people else None
        frames = lambda: ((i / o.fps, img) for i in range(int(o.seconds * o.fps)))
        geo = lambda i, f: (P, n, PM)
    else:
        cap = cv2.VideoCapture(o.src)
        src_fps = cap.get(cv2.CAP_PROP_FPS) or o.fps
        o.fps = round(src_fps)
        cache = {}

        def frames():
            i = 0
            while True:
                ok, f = cap.read()
                if not ok:
                    return
                yield i / src_fps, fit(f, W, H)
                i += 1

        def geo(i, f):
            key = i // o.depth_every
            if key not in cache:
                cache.clear()
                cache[key] = (*geometry(depth_map(f)), person_mask(f) if o.people else None)
            return cache[key]

    if o.snap is not None:
        want = sorted(o.snap)
        k = 0
        for i, (t, f) in enumerate(frames()):
            if k < len(want) and t >= want[k] - 0.5 / o.fps:
                P, n, pm = geo(i, f)
                dest = o.out if len(want) == 1 else o.out.replace('.png', f'_{k}.png')
                cv2.imwrite(dest, render(f, P, n, t, ev, o, pm))
                k += 1
                if k == len(want):
                    break
        return

    ff = sp.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}',
                   '-framerate', str(o.fps), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16',
                   '-pix_fmt', 'yuv420p', '-movflags', '+faststart', o.out], stdin=sp.PIPE)
    for i, (t, f) in enumerate(frames()):
        P, n, pm = geo(i, f)
        ff.stdin.write(render(f, P, n, t, ev, o, pm).tobytes())
    ff.stdin.close()
    if ff.wait():
        raise SystemExit(f'ffmpeg failed ({ff.returncode})')


if __name__ == '__main__':
    main()
