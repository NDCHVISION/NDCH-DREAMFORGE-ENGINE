"""03 AIM anatomy fix (Dec 15, 2026). Owner: "He's shooting from behind his head."

Seen from behind with his head turned to the target, the right (drawing) hand anchors under the
FAR side of his jaw: it is hidden by his head, and only the hooked fingertips show at the front edge
of his chin, on the string. The forearm runs behind his head from the elbow, which points back
toward the camera. pick_03_aim_v1.png drew the hand on the NEAR side, cupping the back of his neck
under the ear, so the string and arrow ran behind his head.

This paints the near-side hand out as clay neck and jaw, adds the fingertips at the chin and redraws
the lower string from the nock. ChatGPT then renders the clay as his real neck and fingers.

python3 hand_03_plate.py -> plate_03_hand.png
"""
import cairocffi as cairo
from PIL import Image

OX = 200  # the planning grid was a crop starting at x=200
SRC = "pick_03_aim_v1.png"


def P(x, y):
    return (x + OX, y)


img = Image.open(SRC).convert("RGB")
W, H = img.size
s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
c = cairo.Context(s)
c.set_line_cap(cairo.LINE_CAP_ROUND)
c.set_line_join(cairo.LINE_JOIN_ROUND)

# 1. the near-side hand becomes the back of his neck and the line of his jaw (clay)
c.new_path()
for i, p in enumerate([(548, 598), (705, 596), (712, 700), (692, 790), (562, 795), (544, 700)]):
    (c.move_to if i == 0 else c.line_to)(*P(*p))
c.close_path()
c.set_source_rgb(0.33, 0.25, 0.20)
c.fill()
# jaw shadow line where the beard meets the neck
c.set_source_rgb(0.12, 0.09, 0.08)
c.set_line_width(10)
c.move_to(*P(548, 700)); c.curve_to(*P(590, 730), *P(640, 735), *P(700, 720)); c.stroke()

# 2. forearm passing behind the head: the sleeve ends where it meets the neck (already in the image)
# 3. three fingertips hooked on the string, peeking out at the front edge of the chin
nock = (552, 650)
for dy in (-14, 12, 36):
    a, b = P(nock[0] + 2, nock[1] + dy), P(nock[0] - 20, nock[1] + dy + 8)
    c.new_path(); c.move_to(*a); c.line_to(*b)
    c.set_source_rgb(0.10, 0.08, 0.07); c.set_line_width(24); c.stroke_preserve()
    c.set_source_rgb(0.62, 0.58, 0.55); c.set_line_width(19); c.stroke()

# 4. the lower string from the nock to the bottom bow tip (the old one left from the wrong hand)
c.set_source_rgb(0.85, 0.83, 0.78)
c.set_line_width(3)
c.move_to(*P(*nock)); c.line_to(*P(200, 1090)); c.stroke()

s.write_to_png("/tmp/_h03.png")
over = Image.open("/tmp/_h03.png").convert("RGBA")
out = img.copy()
out.paste(over, (0, 0), over)
out.save("plate_03_hand.png")
