"""Caption contrast on the exact upload file.

  python3 qc_contrast.py CUT.mp4 CUT.ass [max samples]

For sampled caption moments: the cut's own captions (fill only, no halo) are rendered on black to
find exactly which pixels are letters, and whether each is cream or gold. In the finished frame the
letters' luminance is compared with what sits right around them (a 5 to 16 px ring, the 95th
percentile, so the brightest background next to the text decides). Cream must reach 4.5:1, gold 3:1.
"""
import json
import os
import re
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.abspath(os.path.join(HERE, '..', '..', 'assets', 'fonts'))
cut, ass = sys.argv[1], sys.argv[2]
maxn = int(sys.argv[3]) if len(sys.argv) > 3 else 24


def esc(p):
    return p.replace('\\', '\\\\').replace(':', '\\:').replace("'", "\\'")


def pts(x):
    h, m, s = x.split(':')
    return int(h) * 3600 + int(m) * 60 + float(s)


def lum(img):
    c = np.where(img <= 0.04045, img / 12.92, ((img + 0.055) / 1.055) ** 2.4)
    return c[..., 0] * 0.2126 + c[..., 1] * 0.7152 + c[..., 2] * 0.0722


W, H = map(int, subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height',
                                '-of', 'csv=p=0', cut], capture_output=True, text=True).stdout.strip().split(','))
src = open(ass).read()
fill_only = os.path.join(tempfile.mkdtemp(), 'fill.ass')
open(fill_only, 'w').write('\n'.join(l for l in src.splitlines() if not (l.startswith('Dialogue:') and l.split(',', 9)[8] == 'halo')))


def grab_cut(t):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', cut, '-frames:v', '1', '-f', 'rawvideo',
                          '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(H, W, 3).astype(np.float32) / 255


def grab_text(t):
    vf = f"color=c=black:s={W}x{H}:r=24:d=0.1,setpts=PTS+{t:.3f}/TB,ass='{esc(fill_only)}':fontsdir='{esc(FONTS)}'"
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i', vf, '-frames:v', '1', '-f', 'rawvideo',
                          '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(H, W, 3).astype(np.float32) / 255


times = []
for line in src.splitlines():
    if not line.startswith('Dialogue:'):
        continue
    p = line.split(',', 9)
    if p[3] != 'Aff' or p[8] == 'halo':
        continue
    a, b = pts(p[1]), pts(p[2])
    if '\\t(' in p[9]:
        # karaoke line: six words lit (cream), then the moment the gold "up!" lands (gold only,
        # since the line's own fade-out has already begun by then)
        times += [(min(a + 1.55, b - 0.3), ('cream', 'gold')), (min(a + 1.815, b - 0.1), ('gold',))]
    else:
        times.append(((a + b) / 2, ('cream', 'gold')))
DUR = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', cut],
                           capture_output=True, text=True).stdout)
# skip the last 0.85 s: a reel dissolves there into its own first frame for the loop
times = sorted(t for t in times if 0.05 < t[0] < DUR - 0.85)
if len(times) > maxn:
    times = [times[i] for i in np.linspace(0, len(times) - 1, maxn).round().astype(int)]

rows = []
for t, kinds in times:
    txt, f = grab_text(t), grab_cut(t)
    lt = lum(txt)
    m = Image.fromarray(((lt > 0.3) * 255).astype(np.uint8))
    core = np.array(m.filter(ImageFilter.MinFilter(3))) > 0
    near = np.array(m.filter(ImageFilter.MaxFilter(11))) > 0
    far = np.array(m.filter(ImageFilter.MaxFilter(33))) > 0
    ring = far & ~near
    if core.sum() < 200:
        rows.append(dict(t=round(t, 2), note='no caption on screen'))
        continue
    gold = core & ((txt[..., 0] - txt[..., 2]) > 0.2)
    cream = core & ~gold
    lf = lum(f)
    bg = float(np.percentile(lf[ring], 95))
    out = dict(t=round(t, 2), bg=round(bg, 3))
    for name, mk, need in (('cream', cream, 4.5), ('gold', gold, 3.0)):
        if name not in kinds or mk.sum() < 80:
            continue
        out[name] = round((float(np.median(lf[mk])) + 0.05) / (bg + 0.05), 2)
        out[name + '_ok'] = out[name] >= need
    rows.append(out)
ok = all(r.get('cream_ok', True) and r.get('gold_ok', True) for r in rows)
worst = {k: min((r[k] for r in rows if k in r), default=None) for k in ('cream', 'gold')}
print(json.dumps(dict(file=os.path.basename(cut), samples=len(rows), worst=worst, pass_=ok, rows=rows)))
