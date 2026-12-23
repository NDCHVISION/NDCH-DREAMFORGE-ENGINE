"""02 HOLD hand fix: paint a clay three-finger hook over the pinching hand in cand_02_hold_v1.png.

The face, rain, light and string stay. Only the hand region is repainted, in correct form:
back of the hand toward the camera, index finger above the arrow, middle and ring fingers below,
each hooked around the string at the first joint, wrist running back toward the elbow.
Qwen-Image-Edit then renders the clay hand as his real hand, and hand_02_composite.py puts only
that region back over the original, so nothing else in the frame can drift.

Usage: python3 art/pulled-back/pose/hand_02_plate.py -> plate_02_hand.png, mask_02_hand.png
"""
import os

import cairocffi as cairo
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "cand_02_hold_v1.png")

NOCK = (386, 736)          # where the arrow meets the string
STRING_TOP = (540, 350)
STRING_BOTTOM = (560, 1100)
ARROW_END = (864, 700)
CLAY = (0.55, 0.50, 0.47)
EDGE = (0.10, 0.09, 0.09)


def capsule(c, a, b, r):
    c.new_path()
    c.move_to(*a)
    c.line_to(*b)
    c.set_line_width(2 * r + 4)
    c.set_source_rgb(*EDGE)
    c.stroke_preserve()
    c.set_line_width(2 * r)
    c.set_source_rgb(*CLAY)
    c.stroke()


def main():
    img = Image.open(SRC).convert("RGB")
    W, H = img.size
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    # cover the old hand with the jacket's dark tone, then the clay hand
    c.set_source_rgba(0.05, 0.05, 0.06, 1)
    c.new_path()
    c.move_to(60, 650); c.line_to(400, 640); c.line_to(420, 700); c.line_to(415, 880)
    c.line_to(250, 900); c.line_to(60, 880); c.close_path()
    c.fill()
    nx, ny = NOCK
    # string (under the fingertips) and arrow nock
    c.set_source_rgb(0.12, 0.12, 0.12)
    c.set_line_width(3)
    c.move_to(*STRING_TOP); c.line_to(nx, ny); c.line_to(*STRING_BOTTOM); c.stroke()
    c.set_line_width(9)
    c.move_to(nx - 6, ny); c.line_to(*ARROW_END); c.stroke()
    # forearm and wrist running back toward the elbow
    capsule(c, (0, 800), (210, 760), 62)
    # back of the hand, knuckles toward the string
    c.new_path()
    c.move_to(190, 690); c.curve_to(260, 660, 330, 668, 350, 700)
    c.line_to(355, 830); c.curve_to(300, 860, 230, 860, 185, 830); c.close_path()
    c.set_source_rgb(*EDGE); c.set_line_width(4); c.stroke_preserve()
    c.set_source_rgb(*CLAY); c.fill()
    # three fingers hooked on the string: index above the nock, middle and ring below
    for y0, y1 in ((705, 714), (760, 768), (808, 815)):
        capsule(c, (330, y0), (nx + 4, y1), 17)       # proximal and middle segment across to the string
        capsule(c, (nx + 4, y1), (nx - 10, y1 + 18), 15)  # last joint curling around the string
    # little finger and thumb tucked
    capsule(c, (330, 840), (350, 858), 13)
    capsule(c, (200, 700), (250, 690), 16)
    # arrow nock sits between index and middle finger, over the clay
    c.set_source_rgb(0.04, 0.04, 0.04)
    c.set_line_width(9)
    c.move_to(nx - 8, ny); c.line_to(nx + 40, ny - 2); c.stroke()
    s.write_to_png("/tmp/_hand.png")
    over = Image.open("/tmp/_hand.png").convert("RGBA")
    out = img.copy()
    out.paste(over, (0, 0), over)
    out.save(os.path.join(HERE, "plate_02_hand.png"))
    # composite mask: the repainted region, feathered
    m = over.split()[3].point(lambda a: 255 if a > 0 else 0).filter(ImageFilter.MaxFilter(25)).filter(ImageFilter.GaussianBlur(10))
    m.save(os.path.join(HERE, "mask_02_hand.png"))


if __name__ == "__main__":
    main()
