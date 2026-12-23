"""01 PULL: thin the gold veins in the basalt (Dec 15, 2026). The brief asks for thin gold veins;
the pick's ground cracks ran 10-15 px wide and read as lava.

Gold vein pixels -> skeleton -> a 3 px vein on the skeleton, with a soft glow; the rest of the old
crack is filled with dark rock (Telea inpaint). The cliff veins on the left, already thin, stay.

python3 veins_01_thin.py  (pick_01_pull_v1.png -> pick_01_pull_v2.png)
"""
import cv2
import numpy as np
from PIL import Image
from skimage.morphology import skeletonize

src = cv2.cvtColor(np.asarray(Image.open("pick_01_pull_v1.png").convert("RGB")), cv2.COLOR_RGB2BGR)
H, W = src.shape[:2]
hsv = cv2.cvtColor(src, cv2.COLOR_BGR2HSV)
h, s, v = [hsv[..., i].astype(int) for i in range(3)]
gold = ((h >= 12) & (h <= 35) & (s > 90) & (v > 120)).astype(np.uint8)
# ground only: below the horizon of rock, and not the archer (his sash, gold bow inlay, skin)
region = np.zeros((H, W), np.uint8)
region[1020:, :] = 1
gold &= region
gold = cv2.morphologyEx(gold, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
old = cv2.dilate(gold, np.ones((5, 5), np.uint8))           # the crack plus its glow halo
skel = skeletonize(gold > 0).astype(np.uint8)
core = cv2.dilate(skel, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))
rock = cv2.inpaint(src, old * 255, 7, cv2.INPAINT_TELEA)
# thin vein colour: the original's brightest gold along the skeleton
vein_col = np.median(src[skel > 0], axis=0) if skel.any() else np.array([60, 170, 210])
out = rock.astype(np.float32)
glow = cv2.GaussianBlur(core.astype(np.float32), (0, 0), 3)[..., None]
out = out * (1 - 0.35 * glow) + vein_col * 0.35 * glow
c = cv2.GaussianBlur(core.astype(np.float32), (0, 0), 0.8)[..., None]
out = out * (1 - c) + vein_col * c
cv2.imwrite("pick_01_pull_v2.png", np.clip(out, 0, 255).astype(np.uint8))
print("vein px before", int(gold.sum()), "after", int(core.sum()))
