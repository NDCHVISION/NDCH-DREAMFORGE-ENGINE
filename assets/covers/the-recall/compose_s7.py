"""THE RECALL S7 cover: ChatGPT art to 1080x1920, the title block lifted 62 px (its question runs to two lines), then the official emblem.
Run from the repo root: python3 assets/covers/the-recall/compose_s7.py"""
import numpy as np
from PIL import Image, ImageFilter
LIFT, Y0, Y1 = 62, 1290, 1612                                        # the title, rules and question
a = np.asarray(Image.open('assets/covers/the-recall/RECALL_S7_cover_chatgpt_v4_raw.png').convert('RGB').resize((1080, 1920), Image.LANCZOS)).astype(np.float32)
block = a[Y0:Y1].copy(); out = a.copy(); out[Y0:Y1] = a[1700:1700 + 8].mean((0, 1)); t = np.clip(np.minimum(np.arange(Y1 - Y0), np.arange(Y1 - Y0)[::-1]) / 12, 0, 1)[:, None, None]
out[Y0 - LIFT:Y1 - LIFT] = np.maximum(out[Y0 - LIFT:Y1 - LIFT], block * t)
c = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).convert('RGBA')
e = Image.open('assets/brand/ndch_emblem_gold_rgba.png').convert('RGBA'); e = e.crop(e.getbbox()); e = e.resize((132, round(132 * e.height / e.width)), Image.LANCZOS)
x, y = (1080 - 132) // 2, 1645 - e.height // 2
s = Image.new('RGBA', c.size); s.paste((0, 0, 0, 170), (x, y + 5), e.split()[3]); c = Image.alpha_composite(c, s.filter(ImageFilter.GaussianBlur(7))); c.alpha_composite(e, (x, y))
c.convert('RGB').save('assets/covers/RECALL_S7_cover_vertical.jpg', quality=95, subsampling=0)
