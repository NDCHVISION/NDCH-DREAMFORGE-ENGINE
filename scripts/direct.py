#!/usr/bin/env python3
"""Direct a cut after the clips exist: camera and light moves timed to words (DIRECTION.md rule 43, docs/DIRECTING.md).

  python3 scripts/direct.py dark <video...>                       which stretches are too dark for a phone
  python3 scripts/direct.py render <plan.json> <out.mp4> [--from S --to S]

plan.json: {"source": "cut.mp4", "moves": [{"move": "...", "at": S, "to": S, ...}]}
Free, local (OpenCV + ffmpeg). Works on clean picture: add captions after, so a move never scales the words.
"""
import json, os, subprocess, sys
import cv2
import numpy as np

W, H, FPS = 1080, 1920, 30
DARK_P98, DARK_SECS = 60, 2.0  # brightest 2% of the frame under this for this long reads as a blank screen


def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def dark(path):
    c = cv2.VideoCapture(path)
    fps = c.get(cv2.CAP_PROP_FPS) or FPS
    vals = []
    while True:
        ok, f = c.read()
        if not ok:
            break
        vals.append(np.percentile(cv2.cvtColor(cv2.resize(f, (90, 160), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY), 98))
    spans, start = [], None
    for i, v in enumerate(vals + [255]):
        if v < DARK_P98 and start is None:
            start = i
        elif v >= DARK_P98 and start is not None:
            if (i - start) / fps >= DARK_SECS:
                spans.append((start / fps, i / fps))
            start = None
    return spans, float(np.median(vals)) if vals else 0.0


def camera(moves, t):
    """zoom, centre x, centre y (0 to 1), roll in degrees, from every camera move active at t."""
    z, x, y, roll = 1.0, .5, .5, 0.0
    for m in moves:
        a, b = m["at"], m["to"]
        if not a <= t < b:
            continue
        u, k = (t - a) / (b - a), m["move"]
        fx, fy = m.get("focus", [.5, .5])
        if k == "step_in":            # a cut closer, then it keeps creeping
            z, x, y = m.get("zoom", 1.6) * (1 + m.get("creep", .04) * (t - a)), fx, fy
        elif k == "creep":            # one long, slow approach
            z, x, y = 1 + (m.get("zoom", 1.25) - 1) * ease(u), .5 + (fx - .5) * ease(u), .5 + (fy - .5) * ease(u)
        elif k == "reveal":           # starts on a detail, opens to the whole frame
            q = 1 - ease(u); z, x, y = 1 + (m.get("zoom", 2.6) - 1) * q, .5 + (fx - .5) * q, .5 + (fy - .5) * q
        elif k == "drift":            # slides across the frame
            z = m.get("zoom", 1.35); lo, hi = m.get("across", [.35, .65]); x, y = lo + (hi - lo) * ease(u), fy
    for m in moves:                   # these ride on top of whatever the camera is doing
        k = m["move"]
        if k == "pulse":              # a heartbeat: the frame swells on each beat
            z *= 1 + m.get("amount", .07) * sum(np.exp(-((t - b) / .09) ** 2) for b in m["beats"])
        elif k == "weight":           # a footfall or a blow: the frame drops and settles
            for b in m["beats"]:
                if 0 <= t - b < .7:
                    d = np.exp(-(t - b) / .16) * np.cos((t - b) * 17); y -= m.get("amount", .006) * d; z = max(z, 1.03) * (1 + .008 * d)
        elif k == "sway" and m["at"] <= t < m["to"]:  # unsteady ground, dying away
            q = 1 - (t - m["at"]) / (m["to"] - m["at"]); roll += m.get("degrees", 1.6) * q * np.sin((t - m["at"]) * 2.2); z = max(z, 1.07)
    return z, x, y, roll


def light(f, moves, t, grid):
    for m in moves:
        k = m["move"]
        if k == "flicker":            # a light that struggles, then goes
            e = m.get("amount", .34) * sum(np.exp(-(t - b) / .13) for b in m["beats"] if t >= b)
            if e > .01:
                f = cv2.convertScaleAbs(f, alpha=1 + e)
        elif k == "echo_light" and m["at"] <= t < m["to"]:  # the room is dark until a sound lights it
            cx, cy = m.get("focus", [.5, .6]); life = m.get("life", 2.4); amb = m.get("ambient", .30)
            d = np.hypot((grid[0] - cx) * W, (grid[1] - cy) * H * m.get("flat", 1.0)); g = np.zeros_like(d); ring = np.zeros_like(d)
            for b in m["beats"]:
                s = t - b
                if not 0 <= s < life:
                    continue
                r = s * m.get("speed", 620); fade = min(1, s / .05) * (1 - s / life) ** 1.2
                ring = np.maximum(ring, np.exp(-((d - r) / m.get("width", 16)) ** 2) * fade)
                g = np.maximum(g, np.exp(-np.clip(r - d, 0, None) / 700) / (1 + np.exp((d - r) / 38)) * fade)
            g, ring = (cv2.resize(q.astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)[..., None] for q in (g, ring))
            x = f.astype(np.float32); y = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32)[..., None] / 255
            warm = np.float32(m.get("tint", [.80, 1.02, 1.22]))
            f = np.clip(x * amb + x * warm * g * m.get("gain", 1.5) + ring * m.get("line", 1.0) * np.float32([79, 169, 198]) * (.18 + 2.4 * np.sqrt(y)), 0, 255).astype(np.uint8)
    return f


def frame(f, moves, t, grid):
    if f.shape[:2] != (H, W):
        f = cv2.resize(f, (W, H), interpolation=cv2.INTER_CUBIC)
    f = light(f, moves, t, grid); z, x, y, roll = camera(moves, t)
    if z > 1.001 or roll:
        w, h = W / z, H / z; cx, cy = np.clip(x * W, w / 2, W - w / 2), np.clip(y * H, h / 2, H - h / 2)
        M = cv2.getRotationMatrix2D((float(cx), float(cy)), roll, z); M[0, 2] += W / 2 - cx; M[1, 2] += H / 2 - cy
        f = cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LANCZOS4 if z > 1.02 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        if z > 1.3:
            f = cv2.addWeighted(f, 1.3, cv2.GaussianBlur(f, (0, 0), 1.5), -.3, 0)
    return f


def render(plan_path, out, t0=0.0, t1=1e9):
    p = json.load(open(plan_path)); moves = p["moves"]
    grid = np.meshgrid((np.arange(270) + .5) / 270, (np.arange(480) + .5) / 480)
    c = cv2.VideoCapture(p["source"]); fps = c.get(cv2.CAP_PROP_FPS) or FPS
    o = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-ss", str(t0), "-i", p["source"],
                          "-map", "0:v", "-map", "1:a?", "-shortest", "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "copy", out], stdin=subprocess.PIPE)
    n = 0
    while True:
        ok, f = c.read()
        if not ok or n / fps >= t1:
            break
        if n / fps >= t0:
            o.stdin.write(frame(f, moves, n / fps, grid).tobytes())
        n += 1
    o.stdin.close()
    if o.wait():
        sys.exit("direct: ffmpeg failed")


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) >= 2 and a[0] == "dark":
        bad = 0
        for p in a[1:]:
            if not os.path.exists(p):
                sys.exit(f"direct: not found: {p}")
            s, med = dark(p); bad += len(s)
            print(f"{'✗' if s else '✓'} {os.path.basename(p)}: " + (", ".join(f"{x:.1f} to {y:.1f} s too dark for a phone" for x, y in s) or "readable") + f" (typical highlight {med:.0f}/255)")
        sys.exit(1 if bad else 0)
    if len(a) >= 3 and a[0] == "render":
        g = lambda k, d: float(a[a.index(k) + 1]) if k in a else d
        render(a[1], a[2], g("--from", 0.0), g("--to", 1e9))
    else:
        sys.exit(__doc__)
