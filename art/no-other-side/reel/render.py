"""MOTICLIPS 005 NO WAY ACROSS: picture build (1080x1920, 30 fps). Run from a folder holding c/{reach,plank,wind,drop,far}.mp4
(free-lane takes, drop at 60 fps, the rest 30), slides/ (for hammer.py), fonts/, emblem.png.
Cuts sit on the music's pulse (audio.py). python3 render.py out.mp4 [audio.wav]  |  python3 render.py sheet.jpg"""
import sys, os, subprocess, math, glob
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hammer, hang
W, H, FPS = 1080, 1920, 30
B = lambda n: 0.03 + 0.4665 * n
PL, WI, SN, DR, CL_, HA, RO, END, T = B(4), B(8), B(11.5), B(13), B(18), B(21), B(26), B(32), B(36)
BLOWS = [B(23), B(24), B(25)]
LINES = [(0.0, 1.55, "No way across."), (PL + .20, PL + 1.82, "So you make one."), (B(12) - .42, DR + .03, "One board breaks."), (DR + 1.05, CL_ - .08, "The bridge doesn't."),
         (RO + .50, END - .05, "You didn't have to start over.")]      # wind and hammer carry no words (Astra 6.3)
def load(p):
    c = cv2.VideoCapture(p); o = []
    while True:
        ok, f = c.read()
        if not ok: return o
        o.append(cv2.imencode('.jpg', f, [1, 97])[1])        # kept compressed: raw 1080p clips do not fit in memory
CL = {n: load(f'c/{n}.mp4') for n in ('reach', 'plank', 'wind', 'far')}
FT = glob.glob('fonts/*Bold*')[0]; FONT, FONT_T, FONT_N = (ImageFont.truetype(FT, s) for s in (74, 92, 66)); EMB = cv2.imread('emblem.png', cv2.IMREAD_UNCHANGED)
ease = lambda k: (lambda x: x * x * (3 - 2 * x))(max(0.0, min(1.0, k)))
def at(n, s, fps=30): f = CL[n]; return cv2.imdecode(f[max(0, min(len(f) - 1, int(round(s * fps))))], 1)
def push(img, z, cx, cy, dx=0.0, dy=0.0, border=cv2.BORDER_REFLECT):
    return cv2.warpAffine(img, np.float32([[z, 0, -(z - 1) * cx + dx], [0, z, -(z - 1) * cy + dy]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=border)
RN = np.random.default_rng(3); DROPS = [(RN.uniform(-200, W + 200), RN.uniform(0, H), RN.uniform(1500, 2600), RN.uniform(18, 46), RN.uniform(.10, .28)) for _ in range(170)]
def rain(img, t, amt, slant=.12):                          # one rain across every shot, so the storm is one storm
    if amt <= 0: return img
    l = np.zeros((H, W), np.float32)
    for x, y, v, n, a in DROPS[:int(len(DROPS) * min(1, amt))]:
        yy = (y + v * t) % (H + 100) - 50; xx = (x + slant * v * t) % (W + 400) - 200
        cv2.line(l, (int(xx), int(yy)), (int(xx + slant * n * 1.6), int(yy + n * 1.6)), a, 2, cv2.LINE_AA)
    l = cv2.GaussianBlur(l, (0, 0), .9)[..., None] * min(1.4, amt); return np.clip(img * (1 - l) + 225 * l, 0, 255).astype(np.uint8)
def reach(t): k = t / PL; return rain(push(at('reach', .05 + t * 1.25), 1.03 + .06 * ease(k), 700, 1150), t, .35)
def plank(t):
    """Close on the hands and the board first (nothing like the shot before), then the drop opens under him."""
    u = t - PL; k = ease((u - .55) / 1.6); z = 2.05 - .97 * k; sh = 9 * math.exp(-u * 9)
    return rain(push(at('plank', .2 + u), z, 700 + 60 * k, 850 - 120 * k, sh * math.sin(t * 90), sh * math.cos(t * 70)), t, .45)
def wind(t):
    u = t - WI; k = u / (SN - WI); a = 3 + 9 * k
    return rain(push(at('wind', .25 + u * 1.15), 1.06 + .12 * ease(k), 700, 560, a * math.sin(t * 13) + a * .5 * math.sin(t * 31), a * .7 * math.cos(t * 17)), t, 1.4, .75)
WS = cv2.imread('slides/04_the_wind_v2.png'); SP = cv2.imread('slides/03a_the_snap_v3.png')
SR_ = np.random.default_rng(8); SH = [(SR_.uniform(-330, 330), SR_.uniform(-60, 60), SR_.normal(0, 520), -SR_.uniform(500, 1900), SR_.uniform(8, 34), SR_.uniform(2, 6), SR_.uniform(0, 6.3), SR_.uniform(-16, 16), SR_.uniform(.7, 1.2)) for _ in range(46)]
def snap(t):
    """Half a second, tight on his boot: the weight comes down, the board goes, splinters and rain jump. Then he is gone."""
    u = t - SN; brk = B(12) - SN; sh = 30 * math.exp(-max(0, u - brk) * 8) * (u >= brk)
    if u < brk:                                               # the boot still on a whole board
        z = 2.9; M = np.float32([[z, 0, W / 2 - z * 690], [0, z, H * .60 - z * 1175 + 40 * (u / brk) ** 2]]); return rain(cv2.warpAffine(WS, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT), t, 1.0, .5)
    k = u - brk; h, w = SP.shape[:2]; z = 1.10 + .55 * k; hh = h / 2 / z; hw = hh * 9 / 16; cx = min(max(515, hw), w - hw); cy = min(max(860 + 90 * k, hh), h - hh)
    img = cv2.warpAffine(SP, np.float32([[W / (2 * hw), 0, -(cx - hw) * W / (2 * hw) + sh * math.sin(t * 130)], [0, H / (2 * hh), -(cy - hh) * H / (2 * hh) + sh * math.cos(t * 110)]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    lay = img.copy()
    for x, y, vx, vy, n, wd, a0, sp, sc in SH:                # loose splinters fly on top of the ones in the picture
        X, Y = W / 2 + x + vx * k * 1.6, H * .60 + y + vy * k * 1.2 + 2400 * k * k; a = a0 + sp * k; c = (int(112 * sc), int(164 * sc), int(210 * sc)); q = np.array([[-n, 0], [-n * .3, -wd], [n, -wd * .3], [n * .5, wd]]) * 1.3
        R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]); cv2.fillPoly(lay, [np.int32(q @ R.T + [X, Y])], c, cv2.LINE_AA)
    img = cv2.addWeighted(img, .25, cv2.blur(lay, (3, 7)), .75, 0)
    if k > .37: img = cv2.blur(img, (1, 1 + 2 * int(60 * (k - .37) / .1)))
    return rain(img, t, 1.0, .3)
def drop(t):
    """Close as he falls and the line takes him; then the camera backs away until the whole bridge is in the frame, still standing."""
    u = t - DR; im = hang.frame(u); h, w = im.shape[:2]; k = ease((u - .5) / 1.1); z = 1.62 - .60 * k
    jolt = 26 * math.exp(-max(0, u - hang.FALL) * 7) * (u >= hang.FALL); hh = h / 2 / z; hw = hh * 9 / 16
    cx = min(max(535 - 10 * k, hw), w - hw); cy = min(max(870 - 110 * k + jolt * .5 * math.cos(t * 60), hh), h - hh)
    return rain(cv2.warpAffine(im, np.float32([[W / (2 * hw), 0, -(cx - hw) * W / (2 * hw) + jolt * .4 * math.sin(t * 50)], [0, H / (2 * hh), -(cy - hh) * H / (2 * hh)]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT), t, .7)
CI = cv2.imread('slides/03d_the_climb_v1.png')
def climb(t):
    """He hauls himself up through the gap: head and chest rise, the gloves and the boards do not move."""
    u = t - CL_; h, w = CI.shape[:2]; k = min(1, u / (HA - CL_)); lift = 92 * (1 - ease(k * 1.05)) + 3 * math.sin(u * 21) * math.sin(math.pi * k)     # pixels still to go, with the tremor of the effort
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); s = lambda v: np.clip(v, 0, 1) ** 2 * (3 - 2 * np.clip(v, 0, 1))
    m = s((1215 - yy) / 175) * s((yy - 330) / 260) * s((500 - np.abs(xx - 512)) / 190)
    im = cv2.remap(CI, xx, yy - lift * m, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    z = 1.10 + .17 * ease(k); sh = 11 * math.exp(-u * 9) + 7 * math.exp(-max(0, u - .18) * 9) * (u >= .18); hh = h / 2 / z; hw = hh * 9 / 16; cy = min(max(1250 - .60 * 2 * hh + hh, hh), h - hh)      # the gloves hold their place in the frame
    return rain(cv2.warpAffine(im, np.float32([[W / (2 * hw), 0, -(512 - hw) * W / (2 * hw) + sh * math.sin(t * 100)], [0, H / (2 * hh), -(cy - hh) * H / (2 * hh) + sh * math.cos(t * 80)]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT), t, .8)
def ham(t):
    im = hammer.frame(t, BLOWS, HA); h, w = im.shape[:2]; k = ease((t - HA) / (RO - HA)); hit = max([math.exp(-(t - b) * 16) for b in BLOWS if t >= b] or [0])
    z = 1.42 + .13 * k + .02 * hit; hh = h / 2 / z; hw = hh * 9 / 16; cx = min(max(455 - 25 * k, hw), w - hw); cy = min(max(790 + 60 * k + 5 * hit * math.sin(t * 100), hh), h - hh)
    return rain(cv2.warpAffine(im, np.float32([[W / (2 * hw), 0, -(cx - hw) * W / (2 * hw)], [0, H / (2 * hh), -(cy - hh) * H / (2 * hh)]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT), t, .45)
def far(t):
    """Low on the boot as it takes his weight, then up to the man and the whole bridge behind him."""
    u = t - RO; im = at('far', .15 + u * .58); PAD = 230
    sky = cv2.GaussianBlur(cv2.resize(at('far', .15)[:60], (W, PAD + 90)), (0, 0), 22); a = np.clip((np.arange(PAD + 90) - PAD) / 90, 0, 1)[:, None, None]
    top = im[:90]; ext = sky.astype(np.float32); ext[PAD:] = ext[PAD:] * (1 - a[PAD:]) + top * a[PAD:]
    tall = np.vstack([ext.astype(np.uint8), im[90:]])       # mist above him, so the last line never crosses his face
    k = ease((u - .35) / 1.7); z = 1.9 - .9 * k; cy = (1500 + PAD) * (1 - k) + (H / 2) * k; hh = H / 2 / z; hw = W / 2 / z
    cx = min(max(440 * (1 - k) + 540 * k, hw), W - hw); cy = min(max(cy, hh), H + PAD - hh); sh = 8 * math.exp(-max(0, u - .35) * 8) * (u >= .35)
    return rain(cv2.warpAffine(tall, np.float32([[z, 0, -(cx - hw) * z + sh * math.sin(t * 90)], [0, z, -(cy - hh) * z + sh * math.cos(t * 70)]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT), t, .25)
def caption(img, text, y=205):
    d = ImageDraw.Draw(Image.new('RGB', (4, 4))); bb = d.textbbox((0, 0), text, font=FONT); tw = bb[2] - bb[0]; x = (W - tw) // 2
    band = np.exp(-((np.arange(H, dtype=np.float32) - (y + 48)) / 150.0) ** 2)[:, None] * np.exp(-((np.arange(W, dtype=np.float32) - W / 2) / (tw / 2 + 190)) ** 4)[None, :]
    pil = Image.fromarray(cv2.cvtColor((img * (1 - .52 * band)[..., None]).astype(np.uint8), cv2.COLOR_BGR2RGB)); sh = Image.new('L', pil.size, 0); ImageDraw.Draw(sh).text((x, y), text, font=FONT, fill=230)
    pil = Image.composite(Image.new('RGB', pil.size, (0, 0, 0)), pil, sh.filter(ImageFilter.GaussianBlur(9))); ImageDraw.Draw(pil).text((x, y), text, font=FONT, fill=(245, 242, 235))
    return cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
def endcard(t):
    k = t - END; d = T - END; w = ease(k / .5) * .88; base = far(END - 1 / FPS)
    img = cv2.addWeighted(base, 1 - w, np.full_like(base, (24, 21, 19)), w, 0); a = ease((k - .2) / .3) * (1 - ease((k - (d - .92)) / .34))
    if a > 0:
        pil = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)); dr = ImageDraw.Draw(pil)
        for txt, f, y, col in (("005", FONT_N, 700, (233, 196, 106)), ("NO WAY ACROSS", FONT_T, 790, (245, 242, 235))):
            bb = dr.textbbox((0, 0), txt, font=f); dr.text(((W - bb[2] + bb[0]) // 2, y), txt, font=f, fill=col)
        dr.line([(W // 2 - 150, 930), (W // 2 + 150, 930)], fill=(198, 169, 79), width=3); over = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
        ew = 170; eh = round(EMB.shape[0] * ew / EMB.shape[1]); m = cv2.resize(EMB, (ew, eh), interpolation=cv2.INTER_AREA); x0, y0 = W // 2 - ew // 2, 985; ea = m[..., 3:4] / 255.0
        over[y0:y0 + eh, x0:x0 + ew] = (over[y0:y0 + eh, x0:x0 + ew] * (1 - ea) + m[..., :3] * ea).astype(np.uint8); img = cv2.addWeighted(img, 1 - a, over, a, 0)
    m = ease((k - (d - .78)) / .76)
    return cv2.addWeighted(img, 1 - m, reach(0.0), m, 0) if m > 0 else img
def shot(t):
    for b, f in ((PL, reach), (WI, plank), (SN, wind), (DR, snap), (CL_, drop), (HA, climb), (RO, ham), (END, far)):
        if t < b: return f(t)
    return endcard(t)
def frame(t):
    img = shot(t)
    for s, e, x in LINES:
        if s <= t < e: img = caption(img, x)
    return img
if __name__ == '__main__':
    out = sys.argv[1]
    if out.endswith('.jpg'):
        TS = [0, 1.4, 2.1, 3.4, 4.2, 5.5, 5.66, 5.75, 5.9, 6.05, 6.2, 6.4, 6.7, 7.6, 9.2, 10.2, 11.24, 12.5, 14.6, 16.4]
        ims = [cv2.putText(cv2.resize(frame(t), (225, 400)), f'{t:.1f}', (6, 18), 0, .5, (0, 255, 255), 1) for t in TS]; cv2.imwrite(out, np.vstack([np.hstack(ims[:10]), np.hstack(ims[10:])]))
    else:
        cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-']
        if len(sys.argv) > 2: cmd += ['-i', sys.argv[2], '-c:a', 'aac', '-b:a', '256k', '-shortest']
        p = subprocess.Popen(cmd + ['-c:v', 'libx264', '-crf', '16', '-maxrate', '20M', '-bufsize', '40M', '-preset', 'medium', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
        for n in range(int(T * FPS)): p.stdin.write(frame(n / FPS).tobytes())
        p.stdin.close(); p.wait(); print('done', out)
