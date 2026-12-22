#!/usr/bin/env python3
"""THE ASCENT, second version: 21.5 s -> 15.0 s, from the finished v9 master. No generation, no spend.

What changed from v9 and why (hook-lab checks 5 and 6, trend check 2026-12-21, rule 9):
- the first line is on screen from frame one, lit word by word as it is spoken (v9 opened with no text)
- the voice starts at 0.10 s (v9: 0.30 s)
- PRESSURE, the one scene with no person and the least movement, is out; CARRY closes into the gold seam
  that opened FIRE in v9, so the join is the reel's own
- the other scenes run 5 beats instead of 6; every cut and the end card still land on an Iron Center hit

  python3 recut.py <workdir>      workdir: music.mp3 (library__iron-center), 0*.wav (release vo-ascent)
"""
import subprocess, sys
from pathlib import Path
import cv2, numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
W, H, FPS, SR = 1080, 1920, 30, 48000
SRC = next((HERE.parent / 'render').glob('*_v9.mp4'))
WORK = Path(sys.argv[1])
BEAT = 5.215 / 8
A = 5 * BEAT                                   # CARRY
# (start in v9, end in v9, beats here, narration file, its delay)
SCENES = [(7.80, 11.73, 5, '03', .42), (11.73, 15.64, 5, '04', .50), (15.64, 19.553, 5, '05', .40), (19.80, 21.5, 3, None, 0)]   # end card from 19.80: the rings are past the title
TOTAL = A + sum(s[2] for s in SCENES) * BEAT
N = round(TOTAL * FPS)
BONE, GOLD = (245, 242, 235), (222, 184, 92)
# word, x-line, spoken at (s): read off the narration's energy envelope
WORDS = [('Make', 0, .10), ('the', 0, .37), ('weight', 0, .47), ('part', 1, 1.10), ('of', 1, 1.32), ('your', 1, 1.44), ('strength.', 1, 1.62)]


def text_layers():
    font = ImageFont.truetype(str(HERE / 'lcc.ttf'), 108)
    base = Image.new('RGBA', (W, H)); shade = Image.new('L', (W, H), 0)
    lit = []
    x = [64, 64]
    for word, line, at in WORDS:
        y = 222 + line * 106
        ImageDraw.Draw(base).text((x[line], y), word, font=font, fill=BONE + (255,))
        ImageDraw.Draw(shade).text((x[line], y), word, font=font, fill=255, stroke_width=6)
        layer = Image.new('RGBA', (W, H)); ImageDraw.Draw(layer).text((x[line], y), word, font=font, fill=GOLD + (255,))
        lit.append((at, np.asarray(layer)[150:520, :, 3:].astype(np.float32) / 255))
        x[line] += font.getlength(word + ' ')
    assert max(x) - font.getlength(' ') < W - 60, 'line runs into the margin'
    a = np.asarray(base)[150:520].astype(np.float32)
    s = cv2.GaussianBlur(np.asarray(shade), (0, 0), 16)[150:520, :, None].astype(np.float32) / 255 * .8
    return a[..., 3:] / 255, s, lit


ALPHA, SHADE, LIT = text_layers()
BGR = lambda c: np.array(c[::-1], np.float32)


def add_text(img, t, k=1.0):
    """The opening line; k fades the whole layer (the loop brings it back in over the end card)."""
    roi = img[150:520].astype(np.float32) * (1 - SHADE * k)
    roi = roi * (1 - ALPHA * k) + BGR(BONE) * ALPHA * k
    for at, m in LIT:
        g = np.clip((t - at) / .06, 0, 1) * k
        if g > 0: roi = roi * (1 - m * g) + BGR(GOLD) * m * g
    img[150:520] = np.clip(roi, 0, 255).astype(np.uint8)
    return img


def frames():
    cap = cv2.VideoCapture(str(SRC)); out = []
    while True:
        ok, f = cap.read()
        if not ok: return out
        out.append(f)


def at(src, t):
    """v9 at time t, blending neighbours so the 1.2x scenes keep an even, soft step."""
    p = min(max(t * FPS, 0), len(src) - 1.001); i = int(p); f = p - i
    return src[i].copy() if f < .02 else cv2.addWeighted(src[i], 1 - f, src[i + 1], f, 0)


KERNEL = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31))


def carry(src, t):
    img = at(src, t)
    first = int(round(t * FPS))                                  # v9 opens 35% too bright for four frames; level it for the loop
    if first < 4: img = cv2.convertScaleAbs(img, alpha=(.642, .701, .789, .900)[first])
    beat = np.exp(-6 * (t % BEAT)) if t >= BEAT else 0.           # no pulse on the first beat, so the loop closes
    b, g, r = cv2.split(img)                                      # the gold in the stone burns on each beat
    thin = cv2.morphologyEx(cv2.subtract(r, b), cv2.MORPH_TOPHAT, KERNEL)   # seams only: skin and leather are too broad to pass
    gold = cv2.GaussianBlur(cv2.inRange(thin, 38, 255), (0, 0), 4)
    gold[:460] = 0; gold[980:] = 0
    glow = cv2.merge([cv2.convertScaleAbs(gold, alpha=.10 * beat), cv2.convertScaleAbs(gold, alpha=.34 * beat), cv2.convertScaleAbs(gold, alpha=.55 * beat)])
    img = cv2.add(img, glow)
    z = 1 + .10 * (t / A) ** 1.4 + .012 * beat
    dy = 7 * beat * np.sin(t * 70)
    M = np.float32([[z, 0, (1 - z) * W * .56], [0, z, (1 - z) * H * .44 + dy]])
    img = add_text(cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT), t)
    c = (t - (A - .30)) / .30                                     # the weight closes to a seam of gold
    if c > 0:
        w = max(8, int(W * (1 - c ** 2.2)) // 2 * 2)
        img2 = np.zeros_like(img); x0 = (W - w) // 2
        img2[:, x0:x0 + w] = cv2.resize(img, (w, H), interpolation=cv2.INTER_AREA)
        prof = np.exp(-((np.arange(W) - W / 2) / (14 + 26 * c)) ** 2) * c
        line = (prof[None, :, None] * np.array([95, 205, 255])).astype(np.uint8)
        img = cv2.add(img2, np.repeat(line, H, 0))
    return img


def _flare_mask():
    """Everything around the lettering's rigid box (x 84 on, y down to 612), feathered: v9's sun flare is cut off by that box."""
    y, x = np.mgrid[300:960, 0:520].astype(np.float32)
    ramp = lambda v, lo, hi: np.clip((v - lo) / (hi - lo), 0, 1)
    side = 1 - ramp(x, 80, 88)
    below = ramp(y, 606, 616) * (1 - ramp(x, 200, 520))
    return (np.maximum(side, below) * ramp(y, 300, 400) * (1 - ramp(y, 720, 960)))[..., None]


FLARE = _flare_mask()


def calm_flare(img, k):
    if k <= 0: return img
    roi = img[300:960, :520].astype(np.float32)
    lum = roi.max(2, keepdims=True)
    gain = np.where(lum > 60, (60 + (lum - 60) * .12) / np.maximum(lum, 1), 1)
    img[300:960, :520] = (roi * (1 + (gain - 1) * FLARE * k)).astype(np.uint8)
    return img


class Crown:
    """CROWN, rebuilt from the Runway clip (owner, Dec 21: the background overshadowed his face). v9 laid its glow over him,
    let the letter clean-up eat the pale parts of his face, and slowed him by blending frames. Here nothing sits on
    him: the clip's own light, in-between frames made by optical flow, the line set again with room between its rows."""
    LAST = 44.0                                                   # clip frame he reaches when the scene ends
    ROWS, SIZE, LEAD, X, Y = ('Stand beneath', 'no borrowed', 'authority.'), 66, 76, 62, 322

    def __init__(self):
        cap = cv2.VideoCapture(str(HERE.parent / 'ai/clips/ART_ASCENT_clip05.mp4'))
        raw = [cap.read()[1] for _ in range(int(self.LAST) + 3)]
        box = (slice(222, 392), slice(24, 404))                   # the old lettering; he never walks here
        self.f = []
        for f in raw:
            f = f.copy(); roi = f[box]
            pale = ((roi.max(2) > 78) & (roi.max(2).astype(int) - roi.min(2) < 60)).astype(np.uint8)
            pale[158:] = 0                                        # the arch starts here
            f[box] = cv2.inpaint(roi, cv2.dilate(pale, np.ones((9, 9), np.uint8)), 7, cv2.INPAINT_TELEA)
            soft = cv2.GaussianBlur(f[box], (0, 0), 9); m = np.zeros(roi.shape[:2], np.float32); m[10:140, 10:-14] = 1
            m = cv2.GaussianBlur(m, (0, 0), 5)[..., None]
            f[box] = (f[box] * (1 - m) + soft * m).astype(np.uint8)
            self.f.append(f)
        g = [cv2.cvtColor(f, cv2.COLOR_BGR2GRAY) for f in self.f]
        dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
        self.fw = [dis.calc(a, b, None) for a, b in zip(g, g[1:])]
        self.bw = [dis.calc(b, a, None) for a, b in zip(g, g[1:])]
        h, w = g[0].shape; self.xy = np.dstack(np.meshgrid(np.arange(w), np.arange(h))).astype(np.float32)
        font = ImageFont.truetype(str(HERE / 'lct.ttf'), self.SIZE)
        a = Image.new('L', (W, H)); d = ImageDraw.Draw(a)
        for i, row in enumerate(self.ROWS): d.text((self.X, self.Y + i * self.LEAD), row, font=font, fill=255)
        a = np.asarray(a)[300:600].astype(np.float32)
        self.a = a[..., None] / 255; self.s = cv2.GaussianBlur(a, (0, 0), 12)[..., None] / 255 * .7

    def __call__(self, k, ink=1.0):
        p = k * self.LAST; i = int(p); u = p - i
        if u < .02: img = self.f[i]
        else:                                                     # each side pulled along its own motion, then joined
            a = cv2.remap(self.f[i], self.xy - self.fw[i] * u, None, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            b = cv2.remap(self.f[i + 1], self.xy - self.bw[i] * (1 - u), None, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            img = cv2.addWeighted(a, 1 - u, b, u, 0)
        img = cv2.resize(img, (W, H), interpolation=cv2.INTER_CUBIC)
        img = cv2.addWeighted(img, 1.6, cv2.GaussianBlur(img, (0, 0), 1.6), -.6, 0)
        img = cv2.convertScaleAbs(img, alpha=1.14, beta=2)
        noise = np.empty(img.shape[:2], np.int16); cv2.randn(noise, 0, 3)
        img = cv2.add(img, cv2.merge([noise] * 3), dtype=cv2.CV_8U)
        roi = img[300:600].astype(np.float32) * (1 - self.s * ink)
        img[300:600] = (roi * (1 - self.a * ink) + BGR(BONE) * self.a * ink).astype(np.uint8)
        return img


YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)


def flood(img, v):
    """The light takes the frame in the last five frames, so the end card can open out of it."""
    if v <= 0: return img
    e = v * v * (3 - 2 * v)
    g = np.exp(-(((XX - W * .95) / (420 + 1500 * v)) ** 2 + ((YY - H * .16) / (380 + 1700 * v)) ** 2)) * e
    return cv2.add(img, cv2.merge([(g * c).astype(np.uint8) for c in (70, 150, 215)]))


def picture(src, t):
    if t < A: return carry(src, t)
    t0 = A
    for i, (a, b, beats, *_rest) in enumerate(SCENES):
        d = beats * BEAT
        if t < t0 + d or i == len(SCENES) - 1:
            img = at(src, a + (t - t0) * (b - a) / d)
            left = TOTAL - t
            if i == 2:
                k = (t - t0) / d
                img = CROWN(k, np.clip((t - t0 - .24) / .22, 0, 1))   # the line waits until the last one has gone
                if t - t0 < .33:                                  # out of v9's own cloud bank
                    v = (t - t0) / .33; v = v * v * (3 - 2 * v)
                    img = cv2.addWeighted(img, v, CLOUD, 1 - v, 0)
                img = flood(img, 1 - (d - (t - t0)) / .17)           # five frames: gold, and gone before it can veil him
            if i == 1: img = calm_flare(img, 1 - np.clip((t - t0 - 2.3) / .4, 0, 1))   # gone before the clouds roll in
            if i == len(SCENES) - 1:                              # the flood of light dies away behind the emblem
                g = np.exp(-(t - t0) / .07)
                img = cv2.add(img, np.full_like(img, (int(28 * g), int(66 * g), int(98 * g))))
            if i == len(SCENES) - 1 and left < .60:              # the title goes dark first, then the climber rises for the loop
                img = cv2.convertScaleAbs(src[630], alpha=float(np.clip((left - .30) / .28, 0, 1)))
                if left < .30:
                    u = 1 - left / .30; u = u * u * (3 - 2 * u)
                    first = add_text(cv2.convertScaleAbs(src[0], alpha=.642), 0)
                    img = cv2.add(img, cv2.convertScaleAbs(first, alpha=u))
            return img
        t0 += d


def audio():
    def grab(t0, d):
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t0), '-t', str(d), '-i', str(WORK / 'music.mp3'), '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
        return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()
    n = int(TOTAL * SR); bed = np.zeros((n + SR, 2), np.float32); xf = int(.02 * SR); pos = 0.0; cuts = []
    for k, beats in zip([0, 2, 3, 4, 5], [5] + [s[2] for s in SCENES]):
        d = beats * BEAT; s = grab(10.54 + k * 5.215 - .02, d + .04); r = np.linspace(0, 1, xf)[:, None]
        if pos: s[:xf] *= r
        s[-xf:] *= r[::-1]
        i = int((pos - .02) * SR)
        if i < 0: s = s[-i:]; i = 0
        bed[i:i + len(s)] += s; cuts.append(pos); pos += d
    bed = bed[:n] / np.sqrt(np.mean(bed[:n] ** 2)) * .13
    rng = np.random.default_rng(5); fx = np.zeros((n, 2), np.float32)
    def thump(f, d, t, g):
        x = np.arange(int(d * SR)) / SR
        s = np.sin(2 * np.pi * f * x * (1 + .6 * np.exp(-x / .03))) * np.exp(-x / .18) + rng.normal(0, 1, len(x)) * np.exp(-x / .012) * .25
        i = int(t * SR); e = min(n, i + len(s)); fx[i:e] += (s[:e - i, None] * g).astype(np.float32)
    for c in cuts: thump(46, .9, c, 1.0)
    for b in range(1, 5): thump(52, .5, b * BEAT, .55)
    vo = np.zeros((n, 2), np.float32); env = np.zeros(n)
    starts = [('01', .10)] + [(s[3], c + s[4]) for s, c in zip(SCENES, cuts[1:]) if s[3]]
    for name, t in starts:
        v, sr = sf.read(next(WORK.glob(name + '*.wav')), dtype='float32', always_2d=True); assert sr == SR
        i = int(t * SR); e = min(n, i + len(v)); vo[i:e] += v[:e - i]; env[i:e] = 1
    w = np.hanning(int(.24 * SR)); w /= w.sum()
    from scipy.signal import fftconvolve
    duck = 1 - .55 * fftconvolve(env, w, 'same')
    mix = (bed + fx * .28) * duck[:, None] * .6 + vo / np.abs(vo).max() * .9
    f = int(.2 * SR); mix[-f:] *= np.linspace(1, .4, f)[:, None]
    sf.write(WORK / 'raw.wav', np.clip(mix, -1, 1), SR)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(WORK / 'raw.wav'), '-af', 'acompressor=threshold=-20dB:ratio=2.5:attack=8:release=180:makeup=2,alimiter=limit=0.82:attack=3:release=60,loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', str(SR), str(WORK / 'audio.wav')], check=True)


if __name__ == '__main__':
    CROWN = Crown()
    src = frames()
    CLOUD = cv2.GaussianBlur(at(src, SCENES[2][0]), (0, 0), 60)   # v9's cloud bank, with the last line's letters dissolved in it
    if len(sys.argv) > 2:                                         # stills: recut.py work 0 0.5 1.7 ...
        cv2.imwrite(str(WORK / 'sheet.jpg'), np.hstack([cv2.resize(picture(src, float(t)), (270, 480), interpolation=cv2.INTER_AREA) for t in sys.argv[2:]])); sys.exit()
    audio()
    out = WORK / 'Make_The_Weight_Part_Of_Your_Strength_NDCH_Ascent_second_version_9x16.mp4'
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', str(WORK / 'audio.wav'),
                          '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-maxrate', '24M', '-bufsize', '48M', '-pix_fmt', 'yuv420p',
                          '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '256k', '-t', f'{N / FPS:.4f}', '-movflags', '+faststart', str(out)], stdin=subprocess.PIPE)
    for i in range(N): p.stdin.write(picture(src, i / FPS).tobytes())
    p.stdin.close(); assert p.wait() == 0; print(out, f'{N / FPS:.2f} s')
