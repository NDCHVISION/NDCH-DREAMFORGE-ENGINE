"""005 cover, renamed NO WAY ACROSS: the locked V2 picture with only the title band taken from ChatGPT's V3, and the
exact NDCH emblem set in code (205 px wide at y=1668, as on 003 and 004)."""
import cv2, numpy as np
C = 'assets/covers/moticlips/'
v2 = cv2.imread(C + 'MOTICLIPS_005_NO_OTHER_SIDE_cover_chatgpt_v2_raw.png').astype(np.float32); v3 = cv2.imread(C + 'MOTICLIPS_005_NO_WAY_ACROSS_cover_chatgpt_v3_raw.png').astype(np.float32)
m = np.zeros(v2.shape[:2], np.float32); cv2.rectangle(m, (150, 1085), (790, 1335), 1, -1); m = cv2.GaussianBlur(m, (0, 0), 14)[..., None]
n = cv2.resize(v2 * (1 - m) + v3 * m, (1080, 1920), interpolation=cv2.INTER_LANCZOS4)
e = cv2.imread('assets/brand/ndch_emblem_gold_rgba.png', -1); w = 205; h = round(e.shape[0] * w / e.shape[1]); e = cv2.resize(e, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32)
x, y = 540 - w // 2, 1668; a = e[..., 3:] / 255
s = np.zeros((1920, 1080), np.float32); s[y + 6:y + 6 + h, x:x + w] = a[..., 0]; n = n * (1 - cv2.GaussianBlur(s, (0, 0), 10) * .6)[..., None]
n[y:y + h, x:x + w] = n[y:y + h, x:x + w] * (1 - a) + e[..., :3] * a
# the reel's line changed with the story (Astra 6.3, Dec 29): ONE BOARD BROKE. THE BRIDGE HELD.
from PIL import Image, ImageDraw, ImageFont
fill = np.median(np.concatenate([n[1560:1564, 90:990], n[1614:1618, 90:990]]), axis=(0, 1)).astype(np.float32)
m = np.zeros(n.shape[:2], np.float32); m[1568:1612, 85:995] = 1; m = cv2.GaussianBlur(m, (0, 0), 3)[..., None]
n = n.astype(np.float32) * (1 - m) + fill * m
txt = 'ONE BOARD BROKE. THE BRIDGE HELD.'; f = ImageFont.truetype('assets/fonts/CormorantGaramond-Bold.ttf', 40); tr = 5.0; wd = sum(f.getlength(c) + tr for c in txt) - tr
im = Image.fromarray(n.clip(0, 255).astype(np.uint8)[..., ::-1]); d = ImageDraw.Draw(im); X = 540 - wd / 2
for c in txt: d.text((X, 1567), c, font=f, fill=(232, 224, 208)); X += f.getlength(c) + tr
n = np.asarray(im)[..., ::-1].astype(np.float32)
cv2.imwrite('assets/covers/MOTICLIPS_005_NO_WAY_ACROSS_cover_vertical.jpg', n.clip(0, 255).astype(np.uint8), [1, 95])
