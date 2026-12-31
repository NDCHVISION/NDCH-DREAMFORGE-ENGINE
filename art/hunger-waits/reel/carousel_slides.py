"""MOTICLIPS 004 and 005 carousels: slides with their lines set in. 4:5 (1080x1350) for Instagram and Facebook,
9:16 (1080x1920) for TikTok. Run from the repo root: python3 art/hunger-waits/reel/carousel_slides.py [sheet_dir]
Lines: Astra 6.3, Dec 28 2026. Slide 01 carries the NDCH mark (it is the thumbnail)."""
import cv2, glob, numpy as np, sys
from PIL import Image, ImageDraw, ImageFont
F = 'assets/fonts/CormorantGaramond-Bold.ttf'; OUT = 'assets/artifacts'
em = Image.open('assets/brand/ndch_emblem_gold_rgba.png').convert('RGBA')
H4, N5 = 'art/hunger-waits/slides/', 'art/no-other-side/slides/'
# name, file, line, crop centre x, crop centre y (4:5 and 9:16), line height (4:5, 9:16), line centre x (when the figure holds the middle)
S = {'004_HUNGER_WAITS': [
        ('miss', H4 + '01_strike_miss_v2.png', 'This one misses.', .42, .55, .09, .13),
        ('most', H4 + '04b_the_miss_v1.png', 'Most do.', .43, .62, .92, .86),
        ('stays', H4 + '05_the_return.png', "He doesn't leave.", .5, .6, .88, .82),
        ('listens', H4 + '03_the_ear_v1.png', 'He watches. He listens.', .5, .5, .88, .82),
        ('waits', H4 + '04_the_load_v2.png', 'Hunger knows\nhow to wait.', .42, .5, .87, .82),
        ('strike', H4 + '06_strike_lands_v1.png', '', .5, .6, .09, .14),
        ('one', H4 + '07_he_eats_v1.png', 'He only needs one.', .45, .45, .08, .13)],
     '005_NO_WAY_ACROSS': [
        ('reach', N5 + '01_the_reach_v4.png', 'No way across.', .5, .5, .10, .14),
        ('plank', N5 + '02_the_plank_v1.png', 'So you make one.', .5, .5, .78, .74),
        ('snap', N5 + '03a_the_snap_v3.png', 'One board breaks.', .5, .7, .10, .13),
        ('bridge', N5 + '03b_one_board_v4.png', "The bridge doesn't.", .5, .4, .10, .13),
        ('climb', N5 + '03d_the_climb_v1.png', '', .5, .62, .10, .13),
        ('nail', N5 + '03c_the_nail_on_timber.png', '', .42, .6, .13, .17),
        ('step', N5 + '05_the_far_side_v1.png', "You didn't\nhave to\nstart over.", .5, .5, .135, .17, .775)]}
def make(im, W, H, cx, cy, ly, txt, tx=.5):
    h, w = im.shape[:2]; s = max(W / w, H / h); im = cv2.resize(im, (round(w * s), round(h * s)), interpolation=cv2.INTER_LANCZOS4)
    h, w = im.shape[:2]; x = int(np.clip(cx * w - W / 2, 0, w - W)); y = int(np.clip(cy * h - H / 2, 0, h - H)); f = im[y:y + H, x:x + W].astype(np.float32)
    c = Image.new('L', (W, H), 0); d = ImageDraw.Draw(c); ft = ImageFont.truetype(F, 88); rows = txt.split('\n'); lh = 100; y0 = ly * H - lh * len(rows) / 2
    for i, r in enumerate(rows): d.text((tx * W - d.textlength(r, font=ft) / 2, y0 + i * lh), r, font=ft, fill=255)
    a = np.asarray(c).astype(np.float32) / 255; big = np.clip(cv2.GaussianBlur(cv2.dilate(a, np.ones((25, 25))), (0, 0), 38) * .75, 0, .6)
    sh = np.clip(cv2.GaussianBlur(cv2.dilate(a, np.ones((5, 5))), (0, 0), 6), 0, 1) * .75
    f = f * (1 - np.maximum(big, sh))[..., None]; f = f * (1 - a[..., None]) + np.array([235, 242, 245], np.float32) * a[..., None]
    return np.clip(f, 0, 255).astype(np.uint8)
for ser, rows in S.items():
    for i, (n, p, t, cx, cy, l45, l916, *tx) in enumerate(rows, 1):
        im = cv2.imread(p); assert im is not None, p
        for tag, W, H, ly in (('4x5', 1080, 1350, l45), ('tiktok_916', 1080, 1920, l916)):
            img = make(im, W, H, cx, cy, ly, t, *tx)
            if i == 1:
                e = np.asarray(em.resize((120, round(em.height * 120 / em.width)), Image.LANCZOS)).astype(np.float32); eh, ew = e.shape[:2]
                y, x = int(H * (.92 if tag == '4x5' else .84)) - eh // 2, W // 2 - ew // 2; al = e[..., 3:] / 255
                img[y:y + eh, x:x + ew] = (img[y:y + eh, x:x + ew] * (1 - al) + e[..., [2, 1, 0]] * al).astype(np.uint8)
            cv2.imwrite(f'{OUT}/{ser}_slide_{i:02d}_{n}_{tag}.jpg', img, [cv2.IMWRITE_JPEG_QUALITY, 95])
if len(sys.argv) > 1:
    for ser in S:
        r = [np.hstack([cv2.resize(cv2.imread(f), sz) for f in sorted(glob.glob(f'{OUT}/{ser}_*{tag}.jpg'))]) for tag, sz in (('4x5', (320, 400)), ('tiktok_916', (320, 569)))]
        cv2.imwrite(f'{sys.argv[1]}/carousel_{ser[:3]}.jpg', np.vstack(r))
