"""THE RECALL reel template v2: type in frame space (header, NDCH mark under it, the line word by word with the
narrator, name cards for a cold viewer). Shared by every season's render.py: call setup() once."""
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
ASSETS = '/home/claude/ndch-dreamforge-engine/assets'
SERIF = f'{ASSETS}/fonts/CormorantGaramond-Regular.ttf'
SERIF_B = f'{ASSETS}/fonts/CormorantGaramond-Bold.ttf'
EMB = cv2.imread(f'{ASSETS}/brand/ndch_emblem_gold_rgba.png', cv2.IMREAD_UNCHANGED)
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
ROMAN = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X']
LINES = {}; tl = {}; S = []; SEASON = '1'; NFIRST = 0; NAMECARDS = {}; OFF = 0


def setup(lines, timeline, season, nfirst, namecards, off=0):
    global LINES, tl, S, SEASON, NFIRST, NAMECARDS, OFF
    LINES, tl, S, SEASON, NFIRST, NAMECARDS, OFF = lines, timeline, timeline['starts'], str(season), nfirst, namecards, off


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


LINE_Y, LINE_PX, LEFT = 1270, 60, 64      # v2.1: raised out of the platforms' caption zone; a season sets its own size and weight in reel_cfg.json ('type')
WEIGHT = 0                                # extra stroke in px, for a heavier line without a third font file
_tcache = {}


def _stroke(im, at, wd, f):
    """a word with a fractional extra weight: drawn at 4x with a stroke, brought back down"""
    if not WEIGHT: ImageDraw.Draw(im).text(at, wd, font=f, fill=255); return
    b = ImageDraw.Draw(im).textbbox(at, wd, font=f); x0, y0, x1, y1 = int(b[0]) - 6, int(b[1]) - 6, int(b[2]) + 8, int(b[3]) + 8
    F = ImageFont.truetype(f.path, f.size * 4); t = Image.new('L', ((x1 - x0) * 4, (y1 - y0) * 4))
    ImageDraw.Draw(t).text(((at[0] - x0) * 4, (at[1] - y0) * 4), wd, font=F, fill=255, stroke_width=int(round(WEIGHT * 4)), stroke_fill=255)
    im.paste(t.resize((x1 - x0, y1 - y0), Image.LANCZOS), (x0, y0))


def _word_masks(i):
    """each word of slide i's line as its own mask, plus the header and the wordmark"""
    if i in _tcache: return _tcache[i]
    px = LINE_PX
    _d = ImageDraw.Draw(Image.new('L', (8, 8)))
    while px > 40 and max(_d.textlength(ln, font=ImageFont.truetype(SERIF, px)) for ln in LINES[str(i + 1)]) > W - 2 * LEFT:
        px -= 2                                                   # a line too wide is set smaller, never off the edge
    f_line = ImageFont.truetype(SERIF, px); f_hdr = ImageFont.truetype(SERIF_B, 36); f_mk = ImageFont.truetype(SERIF_B, 32)
    words = []
    y = LINE_Y
    for ln in LINES[str(i + 1)]:
        x = LEFT
        im0 = Image.new('L', (W, H)); dr0 = ImageDraw.Draw(im0)
        for wd in ln.split(' '):
            im = Image.new('L', (W, H)); dr = ImageDraw.Draw(im)
            _stroke(im, (x, y), wd, f_line)
            words.append(np.array(im, np.float32) / 255)
            x += dr0.textlength(wd + ' ', font=f_line)
        y += int(px * 1.16)
    hdr = f'THE RECALL  ·  SEASON {SEASON}' if i == 0 or (OFF and i == len(S) - 1) else f'THE RECALL  ·  {ROMAN[i - OFF]}'
    im = Image.new('L', (W, H)); dr = ImageDraw.Draw(im)
    ws = [dr.textlength(c, font=f_hdr) for c in hdr]; tw = sum(ws) + 9 * (len(hdr) - 1); x = (W - tw) / 2
    for c, w_ in zip(hdr, ws): dr.text((x, 250), c, font=f_hdr, fill=255); x += w_ + 9
    hm = np.array(im, np.float32) / 255
    im = Image.new('L', (W, H)); dr = ImageDraw.Draw(im)
    ws = [dr.textlength(c, font=f_mk) for c in 'NDCH']; tw = sum(ws) + 18; x = 900 - tw
    x = (W - tw) / 2 + 22
    for c, w_ in zip('NDCH', ws): dr.text((x, 302), c, font=f_mk, fill=255); x += w_ + 6
    mk = np.array(im, np.float32) / 255
    e = cv2.resize(EMB, (int(34 * EMB.shape[1] / EMB.shape[0]), 34), interpolation=cv2.INTER_AREA)
    ex, ey = int((W - tw) / 2 - e.shape[1] + 12), 305
    em = np.zeros((H, W, 4), np.float32); em[ey:ey + e.shape[0], ex:ex + e.shape[1]] = e
    shadow_src = np.clip(sum(words) + hm + mk, 0, 1)
    sh = cv2.GaussianBlur(shadow_src, (0, 0), 7)
    _tcache[i] = (words, hm, mk, em, sh, [len(ln.split(' ')) for ln in LINES[str(i + 1)]])
    return _tcache[i]


def type_layer(img, i, t, fade=1.0, line=1.0):
    words, hm, mk, em, sh, _ = _word_masks(i)
    a0, a1 = tl['speech'][i]; at = tl['vo_at'][i]
    s0, s1 = at + a0, at + a1
    text = ' '.join(LINES[str(i + 1)]).split(' ')
    lens = np.cumsum([len(w) + 1 for w in text]); lens = lens / lens[-1]
    # the dark under the line, so it reads over any art
    g = (np.clip((YY[:, :1] - 960) / 260, 0, 1) ** 1.2 * 0.9 + np.clip((YY[:, :1] - 1560) / 200, 0, 1) * 0.3) * fade      # under the line, and the bottom edge sinks to black
    img = img * (1 - g[..., None])
    hk = (1.0 if i == 0 else ease((t - S[i] + 0.05) / 0.35)) * fade
    img = img * (1 - (np.clip((400 - YY[:, :1]) / 200, 0, 1) * 0.72 * fade)[..., None])      # v2.2: the header always sits on dark
    img = img * (1 - 0.6 * hk * np.exp(-((XX - W / 2) / 330) ** 4 - ((YY - 292) / 62) ** 4)[..., None])      # and a soft patch right behind the letters
    vis = np.zeros((H, W), np.float32); shk = np.zeros((H, W), np.float32)
    Q = QUESTION if i == len(S) - 1 else None              # the closing question stands alone: larger, heavier, all there as it is asked
    n1 = sum(len(l.split(' ')) for l in LINES[str(i + 1)][:-len(Q['lines'])]) if Q else 10 ** 6; tq = S[i] + Q['at'] if Q else 0
    for k, m in enumerate(words):
        if k >= n1: break
        k0 = k
        if Q: k0 = 0 if k < len(LINES[str(i + 1)][0].split(' ')) else len(LINES[str(i + 1)][0].split(' '))                # the river line lands in two whole phrases
        wt = s0 + (((tq - 0.95 - s0) * lens[k0 - 1] * (k0 > 0) / lens[n1 - 1]) if Q else (s1 - s0) * (lens[k - 1] if k else 0.0)) - 0.06
        a = (1.0 if i == 0 and k < NFIRST else ease((t - wt) / 0.28)) * fade * line * (1 - ease((t - (tq - 0.3)) / 0.22) if Q else 1.0)      # the hook's first sentence is there on frame one
        if a <= 0: continue
        vis = np.maximum(vis, m * a)
    if Q and t > tq - 0.1:
        a = ease((t - (tq - 0.1)) / 0.22) * fade * line; q = _question(Q); vis = np.maximum(vis, q[0] * a); sh = np.maximum(sh, q[1])
    shk = sh * max(vis.max(), hk * 0.5)
    img = img * (1 - 0.95 * np.clip(shk * 1.4, 0, 1)[..., None])
    img = img * (1 - vis[..., None]) + vis[..., None] * np.array([214, 230, 238], np.float32)
    gold = np.array([98, 172, 214], np.float32)
    hv = hm * hk; img = img * (1 - hv[..., None]) + hv[..., None] * gold
    mv = mk * hk; img = img * (1 - mv[..., None]) + mv[..., None] * gold
    ea = em[..., 3:4] / 255 * hk
    img = img * (1 - ea) + em[..., :3] * ea
    if i in NAMECARDS:                                              # who this is, for a viewer who never heard the tale
        nm, k1 = _namecard(i)
        a = (1.0 if i == 0 else ease((t - S[i] - 0.4) / 0.3)) * (1 - ease((t - S[i] - (NAMECARDS[i][3] if len(NAMECARDS[i]) > 3 else 2.2)) / 0.35)) * fade
        if a > 0:
            img = img * (1 - (0.74 * _scrim(i) * a)[..., None])          # the card sits on its own dark, whatever art is behind it
            img = img * (1 - 0.6 * np.clip(k1, 0, 1)[..., None] * a)
            img = img * (1 - nm[..., None] * a) + nm[..., None] * a * np.array([120, 200, 238], np.float32)
    return img


_qc = []
QUESTION = None                                                   # {'at', 'px', 'y', 'lines'}, set by render_gen


def _question(Q):
    if not _qc:
        im = Image.new('L', (W, H)); dr = ImageDraw.Draw(im); f = ImageFont.truetype(SERIF_B, Q.get('px', 82))
        for n, ln in enumerate(Q['lines']): dr.text((LEFT, Q.get('y', 1236) + n * int(Q.get('px', 82) * 1.14)), ln, font=f, fill=255)
        m = np.array(im, np.float32) / 255; _qc.append((m, cv2.GaussianBlur(m, (0, 0), 7)))
    return _qc[0]


_nc = {}
_sc = {}


def _scrim(i):
    if i not in _sc:
        yc = (NAMECARDS[i][2] if len(NAMECARDS[i]) > 2 else 880) + 52
        y, x = np.mgrid[0:H, 0:W].astype(np.float32)
        _sc[i] = np.clip(1.25 - ((x - W / 2) / 520) ** 4 - ((y - yc) / 135) ** 4 * 0.9, 0, 1) ** 1.2
    return _sc[i]


def _namecard(i):
    if i not in _nc:
        big, small = NAMECARDS[i][:2]
        im = Image.new('L', (W, H)); dr = ImageDraw.Draw(im)
        f1 = ImageFont.truetype(SERIF_B, 52); f2 = ImageFont.truetype(SERIF_B, 54)
        y1 = NAMECARDS[i][2] if len(NAMECARDS[i]) > 2 else 880                                                   # v3: well above the line (was 1080, collided): above the line, out of the platforms' UI zone
        ws = [dr.textlength(c, font=f1) for c in big]; tw = sum(ws) + 12 * (len(big) - 1); x = (W - tw) / 2
        for c, w_ in zip(big, ws): dr.text((x, y1), c, font=f1, fill=255); x += w_ + 12
        tw2 = dr.textlength(small, font=f2); dr.text(((W - tw2) / 2, y1 + 64), small, font=f2, fill=255)
        nm = np.array(im, np.float32) / 255
        _nc[i] = (nm, cv2.GaussianBlur(nm, (0, 0), 9) * 1.6)
    return _nc[i]


