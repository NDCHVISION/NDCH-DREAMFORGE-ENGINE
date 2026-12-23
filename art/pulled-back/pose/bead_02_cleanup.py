"""02 HOLD cleanup (Dec 15, 2026): remove the stray second string under the fingers and tone the
over-done water drops on his head down to a light rain sheen (they read as makeup, not rain).

Skin: drops (bright cores and dark rims) are blended toward the local median skin tone.
Hair: only bright specks, with a small median, so the haircut texture stays.
Eyes, nostrils, lips and the string are protected with feathered ovals.

python3 bead_02_cleanup.py  (pick_02_hold_v1.png -> pick_02_hold_v2.png)
"""
import cv2
import numpy as np
from PIL import Image

img = cv2.cvtColor(np.asarray(Image.open("pick_02_hold_v1.png").convert("RGB")), cv2.COLOR_RGB2BGR)
H, W = img.shape[:2]
m1 = np.zeros((H, W), np.uint8)
cv2.line(m1, (409, 784), (455, 880), 255, 7, cv2.LINE_AA)
out = cv2.inpaint(img, m1, 5, cv2.INPAINT_TELEA)
L = cv2.cvtColor(out, cv2.COLOR_BGR2LAB)[..., 0].astype(int)

area = np.zeros((H, W), np.float32)
cv2.rectangle(area, (40, 200), (500, 740), 1, -1)
for (cx, cy, ax, ay) in [(325, 510, 52, 22), (445, 505, 44, 22), (385, 585, 38, 26), (395, 640, 60, 32)]:
    cv2.ellipse(area, (cx, cy), (ax, ay), 0, 0, 360, 0, -1)
cv2.line(area, (560, 160), (330, 700), 0, 16)
area[np.asarray(Image.open("mask_02_hand_final.png").convert("L")) > 20] = 0
area = cv2.GaussianBlur(area, (0, 0), 10)

labb = cv2.cvtColor(cv2.medianBlur(out, 31), cv2.COLOR_BGR2LAB).astype(int)
skin = ((labb[..., 0] > 70) & (labb[..., 2] > 140)).astype(np.float32)
skin = cv2.GaussianBlur(cv2.erode(skin, np.ones((9, 9))), (0, 0), 4)
hair = 1 - skin

med = cv2.medianBlur(out, 21)
Lm = cv2.cvtColor(med, cv2.COLOR_BGR2LAB)[..., 0].astype(int)
b1 = np.clip((np.abs(L - Lm) - 8) / 14, 0, 1).astype(np.float32)
b1 = cv2.GaussianBlur(cv2.dilate(b1, np.ones((5, 5))), (0, 0), 1.5)
med7 = cv2.medianBlur(out, 7)
L7 = cv2.cvtColor(med7, cv2.COLOR_BGR2LAB)[..., 0].astype(int)
b2 = np.clip((L - L7 - 10) / 12, 0, 1).astype(np.float32)
b2 = cv2.GaussianBlur(cv2.dilate(b2, np.ones((3, 3))), (0, 0), 1)

a1 = (b1 * skin * area * 0.85)[..., None]
a2 = (b2 * hair * area * 0.9)[..., None]
o = out * (1 - a1) + med * a1
o = (o * (1 - a2) + med7 * a2).astype(np.uint8)
cv2.imwrite("pick_02_hold_v2.png", o)
