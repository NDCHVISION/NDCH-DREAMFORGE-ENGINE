"""07 HE EATS, made ready to move: the raven frozen in mid-flight and the still breath cloud come out (Gemini, Dec 29: a bird
hanging in the air for three seconds says "slideshow"), and a second plate has the tongue back in the mouth."""
import cv2, numpy as np
A = cv2.imread('slides/07_he_eats_v1.png'); h, w = A.shape[:2]
# the forest behind him, rebuilt: colour row by row from the clean strip beside the bird, texture tiled from the same strip
Y0, Y1 = 684, 1016; strip = A[Y0:Y1, 264:312].astype(np.float32); low = cv2.GaussianBlur(strip, (0, 0), 9); tex = strip - low
row = np.median(low, axis=1); top = np.median(A[676:690, 20:150].astype(np.float32), axis=(0, 1)); cut = 800 - Y0
k = np.linspace(0, 1, cut)[:, None]; row[:cut] = top * (1 - k) + row[cut] * k                     # the strip's upper part is the breath cloud and his mane
body = tex[cut:cut + 165]; tex2 = np.vstack([body[::-1], body])[-cut:]; tex[:cut] = tex2                 # so its texture comes from below
rg = np.random.default_rng(1); H0 = Y1 - Y0; g = lambda sx, sy: (lambda q: q / q.std())(cv2.GaussianBlur(rg.normal(0, 1, (H0, 330)).astype(np.float32), (0, 0), sigmaX=sx, sigmaY=sy))
sd = tex[cut:cut + 165].std(); far = np.clip(1 - (np.arange(H0) - (980 - Y0)) / 20, .3, 1)[:, None]                  # boughs out of focus: no tile, so nothing repeats
wide = ((.55 * g(2.2, 3.5) + .5 * g(7, 11) + .35 * g(22, 14)) * sd * .75 * far)[..., None] * np.array([1.05, 1, .95], np.float32)
row = cv2.blur(row, (1, 9))
new = row[:, None] + wide + rg.normal(0, 1.2, wide.shape[:2] + (1,))
m = np.zeros((h, w), np.float32); cv2.fillPoly(m, [np.int32([(-20, 696), (262, 676), (284, 700), (286, 765), (268, 800), (268, 1008), (-20, 1008)])], 1.0)
m = cv2.GaussianBlur(m, (0, 0), 4); m[:, 292:] = 0; m *= np.clip((np.arange(h) - 684) / 26, 0, 1)[:, None] ** .8; m = m[Y0:Y1, :330, None]
D = A.copy(); q = np.zeros((h, w), np.float32); cv2.fillPoly(q, [np.int32([(-10, 700), (150, 700), (160, 668), (262, 664), (272, 700), (282, 790), (-10, 790)])], 1.0); q = cv2.GaussianBlur(q, (0, 0), 7)[..., None]; q[:, 288:] = 0
base = cv2.GaussianBlur(np.minimum(cv2.erode(A, np.ones((15, 15), np.uint8)), np.uint8(top)), (0, 0), 9)            # feather tips and the still breath cloud go first
D = (D * (1 - q) + base * q).astype(np.uint8); D[Y0:Y1, :330] = np.clip(D[Y0:Y1, :330] * (1 - m) + new * m, 0, 255).astype(np.uint8)
cv2.imwrite('slides/07_he_eats.png', D)
hsv = cv2.cvtColor(D, cv2.COLOR_BGR2HSV); t = np.zeros((h, w), np.uint8); r = np.s_[700:752, 398:434]
t[r] = (((hsv[r][..., 0] < 12) | (hsv[r][..., 0] > 160)) & (hsv[r][..., 1] > 70)).astype(np.uint8); t = cv2.dilate(cv2.morphologyEx(t, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)), np.ones((5, 5), np.uint8))
cv2.imwrite('slides/07_he_eats_closed.png', cv2.inpaint(D, t, 5, cv2.INPAINT_TELEA))
