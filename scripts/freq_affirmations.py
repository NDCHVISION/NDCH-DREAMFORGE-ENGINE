"""Make AFFIRMATIONS read at thumbnail size on the marble FREQ covers, the same on every episode.

Swaps the small word for the large one cut from the approved cover (assets/covers/templates/freq_affirmations.png).
Everything else on the cover stays as it is. Horizontal or vertical is read from the picture's shape.

    python3 scripts/freq_affirmations.py IN.jpg OUT.jpg

`npm run freq:qc` and `npm test` check every cover from 006 on against the approved look (lib/freq-qc.ts).
"""
import os, sys
import cv2
import numpy as np
from PIL import Image, ImageFilter

WORD = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets/covers/templates/freq_affirmations.png')
# size, the small word's box to erase, the large word's box (x0, y0, x1, y1)
LAYOUT = {
    'horizontal': ((1920, 1080), (690, 716, 1775, 862), (588, 768, 1842, 940)),
    'vertical': ((1080, 1920), (130, 1266, 950, 1364), (80, 1276, 1000, 1412)),
}


def load(path):
    im = Image.open(path).convert('RGB')
    size, old, new = LAYOUT['horizontal' if im.width > im.height else 'vertical']
    return im.resize(size, Image.LANCZOS) if im.size != size else im, old, new


def word(box):
    return Image.open(WORD).convert('RGBA').resize((box[2] - box[0], box[3] - box[1]), Image.LANCZOS)


def score(path):
    """How closely the word on the cover matches the template's, -1 to 1."""
    im, _, box = load(path)
    w = word(box)
    a = np.array(w.split()[3]).astype(float)
    b = np.array(im.crop(box).convert('L')).astype(float)
    return float(np.corrcoef(a.ravel(), b.ravel())[0, 1])


def make(src, out):
    im, old, new = load(src)
    if score(src) > .9:
        sys.exit(f'{src} already has the large AFFIRMATIONS')
    a = np.array(im)
    x0, y0, x1, y1 = old
    mask = np.zeros(a.shape[:2], np.uint8)
    mask[y0:y1, x0:x1] = (a[y0:y1, x0:x1].max(2) > 44).astype(np.uint8) * 255
    # the stone right behind the small word is near black, so fill with that; inpainting drags the flare's glow down
    soft = cv2.GaussianBlur(cv2.dilate(mask, np.ones((15, 15), np.uint8)), (0, 0), 4)[:, :, None] / 255
    stone = np.clip(np.random.default_rng(6).normal(7, 2, a.shape[:2] + (1,)), 0, 14)
    im = Image.fromarray((a * (1 - soft) + stone * soft).astype(np.uint8))
    w = word(new)
    m = Image.new('L', im.size)
    m.paste(w.split()[3], new[:2])
    # a soft dark halo, so a gold vein behind the last letters can't eat into them
    halo = m.filter(ImageFilter.MaxFilter(21)).filter(ImageFilter.GaussianBlur(7))
    im.paste((0, 0, 0), (0, 0), halo)
    im.paste(w, new[:2], w)
    im.save(out, quality=93, subsampling=0)
    print(out, os.path.getsize(out), f'match {score(out):.3f}')


if __name__ == '__main__':
    make(*sys.argv[1:3])
