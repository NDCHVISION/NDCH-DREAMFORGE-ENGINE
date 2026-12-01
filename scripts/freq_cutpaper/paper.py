"""Cut-paper renderer for FREQ visuals (numpy + Pillow, no browser).

Every shape is a sheet of paper: deckled edges, fibre grain that travels with its layer,
and a soft cast shadow on whatever lies under it. Layers sit at a depth (0 = sky, 1 = the
camera's own plane, >1 = foreground) so camera moves give real parallax.
"""
from __future__ import annotations

import hashlib
import math
from dataclasses import dataclass

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont


def hexrgb(h: str) -> np.ndarray:
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)], dtype=np.float32)


# ---------------------------------------------------------------- paper grain
_GRAIN: np.ndarray | None = None
GRAIN_SIZE = 2304


def grain() -> np.ndarray:
    global _GRAIN
    if _GRAIN is None:
        rng = np.random.default_rng(7)
        n = GRAIN_SIZE
        acc = np.zeros((n, n), np.float32)
        for cells, amp in ((24, 0.030), (96, 0.022), (384, 0.016), (n, 0.020)):
            small = Image.fromarray((rng.random((cells, cells)) * 255).astype(np.uint8))
            big = np.asarray(small.resize((n, n), Image.BICUBIC), np.float32) / 255.0 - 0.5
            acc += big * amp * 2
        # fibres: short pale streaks
        fib = Image.new('L', (n, n), 0)
        d = ImageDraw.Draw(fib)
        for _ in range(9000):
            x, y = rng.random(2) * n
            a = rng.random() * math.pi
            L = 6 + rng.random() * 26
            d.line([(x, y), (x + math.cos(a) * L, y + math.sin(a) * L)], fill=int(40 + rng.random() * 60), width=1)
        fib = np.asarray(fib.filter(ImageFilter.GaussianBlur(0.6)), np.float32) / 255.0
        acc += fib * 0.05
        _GRAIN = (1.0 + acc).astype(np.float32)
    return _GRAIN


# ---------------------------------------------------------------- deckled edges
def deckle(points, seed: int, step: float = 10.0, amp: float = 1.6):
    """Subdivide a closed polygon and nudge each new point off the edge: a torn/cut edge."""
    rng = np.random.default_rng(seed)
    out = []
    pts = list(points)
    for i in range(len(pts)):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % len(pts)]
        L = math.hypot(x1 - x0, y1 - y0)
        k = max(1, int(L / step))
        nx, ny = (-(y1 - y0) / (L or 1), (x1 - x0) / (L or 1))
        for j in range(k):
            f = j / k
            off = 0.0 if j == 0 else (rng.random() - 0.5) * 2 * amp
            out.append((x0 + (x1 - x0) * f + nx * off, y0 + (y1 - y0) * f + ny * off))
    return out


def seed_of(*vals) -> int:
    return int(hashlib.md5(repr(vals).encode()).hexdigest()[:8], 16)


# ---------------------------------------------------------------- camera
@dataclass
class Cam:
    x: float = 540.0     # design-space point the camera looks at
    y: float = 960.0
    z: float = 1.0       # zoom
    rot: float = 0.0     # degrees, small dutch tilts only


class Frame:
    def __init__(self, W: int, H: int, cam: Cam, design=(1080, 1920)):
        self.W, self.H = W, H
        self.cam = cam
        self.DW, self.DH = design
        self.img = np.zeros((H, W, 3), np.float32)
        # fit design space into the frame (cover)
        self.base = max(W / self.DW, H / self.DH)

    # design -> screen for a layer at depth d
    def tf(self, pts, d: float):
        c = self.cam
        cx = self.DW / 2 + (c.x - self.DW / 2) * d
        cy = self.DH / 2 + (c.y - self.DH / 2) * d
        z = (1 + (c.z - 1) * d) * self.base
        r = math.radians(c.rot * d)
        cr, sr = math.cos(r), math.sin(r)
        out = []
        for x, y in pts:
            dx, dy = (x - cx) * z, (y - cy) * z
            out.append((dx * cr - dy * sr + self.W / 2, dx * sr + dy * cr + self.H / 2))
        return out

    def scale(self, d: float) -> float:
        return (1 + (self.cam.z - 1) * d) * self.base

    # ------------------------------------------------------------ fills
    def sky(self, stops):
        """Vertical gradient. stops = [(0..1, '#hex'), ...]"""
        ys = np.linspace(0, 1, self.H, dtype=np.float32)
        col = np.zeros((self.H, 3), np.float32)
        for i in range(3):
            col[:, i] = np.interp(ys, [s for s, _ in stops], [hexrgb(c)[i] for _, c in stops])
        g = grain()[: self.H, : self.W]
        self.img[:] = col[:, None, :] * (0.6 + 0.4 * g[..., None])

    def _mask(self, polys_screen, lines_screen=None):
        """Antialiased mask (2x supersampled) for screen-space polygons, cropped to bbox."""
        xs = [p[0] for poly in polys_screen for p in poly]
        ys = [p[1] for poly in polys_screen for p in poly]
        if lines_screen:
            for pts, w in lines_screen:
                xs += [p[0] - w for p in pts] + [p[0] + w for p in pts]
                ys += [p[1] - w for p in pts] + [p[1] + w for p in pts]
        if not xs:
            return None
        x0 = max(0, int(math.floor(min(xs))) - 2)
        y0 = max(0, int(math.floor(min(ys))) - 2)
        x1 = min(self.W, int(math.ceil(max(xs))) + 3)
        y1 = min(self.H, int(math.ceil(max(ys))) + 3)
        if x1 <= x0 or y1 <= y0:
            return None
        m = Image.new('L', ((x1 - x0) * 2, (y1 - y0) * 2), 0)
        d = ImageDraw.Draw(m)
        for poly in polys_screen:
            if len(poly) >= 3:
                d.polygon([((x - x0) * 2, (y - y0) * 2) for x, y in poly], fill=255)
        if lines_screen:
            for pts, w in lines_screen:
                d.line([((x - x0) * 2, (y - y0) * 2) for x, y in pts], fill=255, width=max(1, int(w * 2)), joint='curve')
        m = m.reduce(2)
        return (x0, y0, x1, y1), np.asarray(m, np.float32) / 255.0

    def piece(self, polys, color: str, d: float = 1.0, alpha: float = 1.0, shadow: float = 0.55,
              sh_off=(5, 8), sh_blur=9, tex: float = 1.0, lines=None, edge=True, light=None):
        """One sheet of paper (may be several polygons of the same colour)."""
        if alpha <= 0.002:
            return
        polys_d = []
        for poly in polys:
            if edge and len(poly) >= 3:
                polys_d.append(deckle(poly, seed_of(round(poly[0][0], 1), round(poly[0][1], 1), len(poly), color)))
            else:
                polys_d.append(poly)
        s = self.scale(d)
        scr = [self.tf(p, d) for p in polys_d]
        lscr = [(self.tf(pts, d), w * s) for pts, w in (lines or [])]
        res = self._mask(scr, lscr)
        if res is None:
            return
        (x0, y0, x1, y1), m = res
        m = m * alpha
        # cast shadow on what is below
        if shadow > 0:
            ox, oy = sh_off[0] * s, sh_off[1] * s
            pad = int(sh_blur * s * 3 + abs(ox) + abs(oy)) + 2
            X0, Y0 = max(0, x0 - pad), max(0, y0 - pad)
            X1, Y1 = min(self.W, x1 + pad), min(self.H, y1 + pad)
            big = np.zeros((Y1 - Y0, X1 - X0), np.float32)
            sx0, sy0 = x0 - X0 + int(ox), y0 - Y0 + int(oy)
            hh, ww = m.shape
            a0, b0 = max(0, sy0), max(0, sx0)
            a1, b1 = min(big.shape[0], sy0 + hh), min(big.shape[1], sx0 + ww)
            if a1 > a0 and b1 > b0:
                big[a0:a1, b0:b1] = m[a0 - sy0:a1 - sy0, b0 - sx0:b1 - sx0]
                q = 4
                small = Image.fromarray((big * 255).astype(np.uint8)).resize(
                    (max(1, big.shape[1] // q), max(1, big.shape[0] // q)), Image.BILINEAR)
                small = small.filter(ImageFilter.GaussianBlur(max(0.5, sh_blur * s / q)))
                sh = np.asarray(small.resize((big.shape[1], big.shape[0]), Image.BILINEAR), np.float32) / 255.0
                reg = self.img[Y0:Y1, X0:X1]
                reg *= (1 - sh[..., None] * shadow)
        # paper fill with grain that travels with the layer
        g = grain()
        c = self.cam
        offx = int((c.x - self.DW / 2) * d * self.scale(d)) % (GRAIN_SIZE - self.W - 4)
        offy = int((c.y - self.DH / 2) * d * self.scale(d)) % (GRAIN_SIZE - self.H - 4)
        gt = g[y0 + offy:y1 + offy, x0 + offx:x1 + offx]
        col = hexrgb(color)
        fill = col[None, None, :] * (1 + (gt[..., None] - 1) * tex * 1.6)
        if light is not None:  # light = (sx, sy, radius, strength) in design coords -> brighten toward a point
            lx, ly = self.tf([(light[0], light[1])], d)[0]
            yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
            dist = np.sqrt((xx - lx) ** 2 + (yy - ly) ** 2) / (light[2] * s)
            fill = fill * (1 + light[3] * np.clip(1 - dist, 0, 1)[..., None] ** 2)
        reg = self.img[y0:y1, x0:x1]
        reg[:] = reg * (1 - m[..., None]) + fill * m[..., None]

    def glow(self, x, y, r, color: str, strength: float, d: float = 1.0, falloff: float = 2.0):
        """Additive light (lantern, sun, cracks). Screen blend so it never clips hard."""
        (sx, sy), = self.tf([(x, y)], d)
        R = r * self.scale(d)
        x0, x1 = max(0, int(sx - R)), min(self.W, int(sx + R) + 1)
        y0, y1 = max(0, int(sy - R)), min(self.H, int(sy + R) + 1)
        if x1 <= x0 or y1 <= y0:
            return
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        k = np.clip(1 - np.sqrt((xx - sx) ** 2 + (yy - sy) ** 2) / R, 0, 1) ** falloff * strength
        col = hexrgb(color)
        reg = self.img[y0:y1, x0:x1]
        reg[:] = 1 - (1 - reg) * (1 - col[None, None, :] * k[..., None])

    def glow_mask(self, polys=None, lines=None, color='#E8C46A', strength=1.0, blur=18, d=1.0):
        """Bloom around shapes (gold cracks)."""
        s = self.scale(d)
        scr = [self.tf(p, d) for p in (polys or [])]
        lscr = [(self.tf(pts, d), w * s) for pts, w in (lines or [])]
        res = self._mask(scr, lscr)
        if res is None:
            return
        (x0, y0, x1, y1), m = res
        pad = int(blur * s * 3)
        X0, Y0, X1, Y1 = max(0, x0 - pad), max(0, y0 - pad), min(self.W, x1 + pad), min(self.H, y1 + pad)
        big = np.zeros((Y1 - Y0, X1 - X0), np.float32)
        big[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0] = m
        q = 4
        small = Image.fromarray((np.clip(big, 0, 1) * 255).astype(np.uint8)).resize(
            (max(1, big.shape[1] // q), max(1, big.shape[0] // q)), Image.BILINEAR)
        small = small.filter(ImageFilter.GaussianBlur(max(0.5, blur * s / q)))
        k = np.asarray(small.resize((big.shape[1], big.shape[0]), Image.BILINEAR), np.float32) / 255.0 * strength
        col = hexrgb(color)
        reg = self.img[Y0:Y1, X0:X1]
        reg[:] = 1 - (1 - reg) * (1 - col[None, None, :] * np.clip(k, 0, 1)[..., None])

    def vignette(self, strength=0.45):
        yy, xx = np.mgrid[0:self.H, 0:self.W].astype(np.float32)
        r = np.sqrt(((xx - self.W / 2) / (self.W * 0.75)) ** 2 + ((yy - self.H / 2) / (self.H * 0.75)) ** 2)
        self.img *= (1 - strength * np.clip(r, 0, 1) ** 2)[..., None]

    def grade(self, floor='#0E0D0B', gamma=1.0):
        """Never full black: lift the floor to a warm near-black."""
        self.img = np.clip(self.img, 0, 1)
        if gamma != 1.0:
            self.img **= gamma
        f = hexrgb(floor)
        self.img = f[None, None, :] + self.img * (1 - f[None, None, :])

    def to_image(self) -> Image.Image:
        return Image.fromarray((np.clip(self.img, 0, 1) * 255 + 0.5).astype(np.uint8), 'RGB')


# ---------------------------------------------------------------- shape helpers
def rect(x, y, w, h):
    return [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]


def ellipse(cx, cy, rx, ry, n=40, a0=0.0, a1=2 * math.pi):
    return [(cx + rx * math.cos(a0 + (a1 - a0) * i / n), cy + ry * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + (0 if a1 - a0 >= 2 * math.pi - 1e-6 else 1))]


def ridge(x0, x1, base_y, peaks, seed, rough=18.0, step=24.0):
    """A mountain silhouette: peaks = [(x, y), ...]; filled down to base_y."""
    rng = np.random.default_rng(seed)
    pts = [(x0, base_y)]
    xs = [x0] + [p[0] for p in peaks] + [x1]
    ys = [peaks[0][1] + 260] + [p[1] for p in peaks] + [peaks[-1][1] + 260]
    x = x0
    while x <= x1:
        y = float(np.interp(x, xs, ys)) + (rng.random() - 0.5) * rough
        pts.append((x, y))
        x += step * (0.6 + rng.random() * 0.8)
    pts.append((x1, float(np.interp(x1, xs, ys))))
    pts.append((x1, base_y))
    return pts


def lerp(a, b, t):
    return a + (b - a) * t


def ease(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)
