"""MOTICLIPS 002 PULLED BACK: pose plates for pose-guided generation.

Each plate is a clay mannequin drawn to real archery form, with the bow, string and arrow placed
by geometry, on a rough storm-ridge layout. Qwen-Image-Edit then turns the plate into the
photoreal archer while keeping the pose, so the hands, string and arrow are right before any
generation happens (the Qwen picks of Dec 9 failed exactly there).

Form (BRIEF.md research): bow arm straight to the target, elbow turned down and out; three-finger
hook, one finger above the nock and two below; drawing elbow in line with the arrow; anchor with the
string on the tip of the nose and the forefinger under the jaw. At full draw the limbs bend toward
the archer and the string makes a sharp V to the nock.

Usage: python3 art/pulled-back/pose/pose_plates.py  -> art/pulled-back/pose/plate_0N_*.png (1056x1584, 2:3)
"""
import math
import os

import cairocffi as cairo

W, H = 1056, 1584
OUT = os.path.dirname(os.path.abspath(__file__))

CLAY = (0.62, 0.60, 0.57)
CLAY_DARK = (0.40, 0.38, 0.36)
LINE = (0.08, 0.08, 0.08)
BOW = (0.06, 0.06, 0.06)
GOLD = (0.78, 0.66, 0.31)
STRING = (0.95, 0.93, 0.88)


def new():
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    c = cairo.Context(s)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    return s, c


def sky(c, horizon=0.62):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, 0.10, 0.10, 0.11)
    g.add_color_stop_rgb(horizon - 0.08, 0.20, 0.17, 0.14)
    g.add_color_stop_rgb(horizon, 0.55, 0.42, 0.20)  # the one break of gold light
    g.add_color_stop_rgb(horizon + 0.04, 0.16, 0.15, 0.15)
    g.add_color_stop_rgb(1, 0.08, 0.08, 0.08)
    c.set_source(g)
    c.paint()


def ridge(c, pts, shade=(0.07, 0.07, 0.07)):
    c.move_to(*pts[0])
    for p in pts[1:]:
        c.line_to(*p)
    c.line_to(W, H)
    c.line_to(0, H)
    c.close_path()
    c.set_source_rgb(*shade)
    c.fill()


def limb(c, a, b, ra, rb, fill=CLAY):
    """Tapered capsule from a (radius ra) to b (radius rb)."""
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    n = ang + math.pi / 2
    c.new_path()
    c.arc(b[0], b[1], rb, n - math.pi, n)
    c.arc(a[0], a[1], ra, n, n + math.pi)
    c.close_path()
    c.set_source_rgb(*fill)
    c.fill_preserve()
    c.set_source_rgb(*LINE)
    c.set_line_width(3)
    c.stroke()


def blob(c, pts, fill=CLAY):
    """Smooth closed shape through pts (Catmull-Rom)."""
    n = len(pts)
    c.new_path()
    c.move_to(*pts[0])
    for i in range(n):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        c.curve_to(*c1, *c2, *p2)
    c.close_path()
    c.set_source_rgb(*fill)
    c.fill_preserve()
    c.set_source_rgb(*LINE)
    c.set_line_width(3)
    c.stroke()


def bow(c, grip, half, bend, facing=1, width=22):
    """Recurve at full draw, vertical, grip centre `grip`, limb length `half`.
    Limbs bend toward the archer (opposite `facing`) by `bend`; tips recurve back out."""
    gx, gy = grip
    back = -facing * bend
    for sgn in (-1, 1):
        tip = (gx + back * 0.55 + facing * 28, gy + sgn * half)
        c.new_path()
        c.move_to(gx, gy + sgn * 40)
        c.curve_to(gx + back * 0.15, gy + sgn * half * 0.45,
                   gx + back, gy + sgn * half * 0.80,
                   gx + back * 0.80, gy + sgn * half * 0.93)
        c.curve_to(gx + back * 0.65, gy + sgn * half * 0.98,
                   tip[0] - facing * 6, tip[1], tip[0], tip[1])
        c.set_source_rgb(*BOW)
        c.set_line_width(width)
        c.stroke_preserve()
        c.set_source_rgb(*GOLD)
        c.set_line_width(3)
        c.stroke()
    # riser
    c.new_path()
    c.rectangle(gx - 14, gy - 60, 28, 120)
    c.set_source_rgb(*BOW)
    c.fill()
    tips = [(gx + back * 0.55 + facing * 28, gy - half), (gx + back * 0.55 + facing * 28, gy + half)]
    return tips


def string(c, top, nock, bottom):
    c.new_path()
    c.move_to(*top)
    c.line_to(*nock)
    c.line_to(*bottom)
    c.set_source_rgb(*STRING)
    c.set_line_width(3)
    c.stroke()


def arrow(c, nock, tip, fletch=True):
    c.new_path()
    c.move_to(*nock)
    c.line_to(*tip)
    c.set_source_rgb(0.02, 0.02, 0.02)
    c.set_line_width(9)
    c.stroke()
    ang = math.atan2(tip[1] - nock[1], tip[0] - nock[0])
    ux, uy = math.cos(ang), math.sin(ang)
    # head
    c.new_path()
    c.move_to(tip[0] + ux * 34, tip[1] + uy * 34)
    c.line_to(tip[0] - uy * 11, tip[1] + ux * 11)
    c.line_to(tip[0] + uy * 11, tip[1] - ux * 11)
    c.close_path()
    c.set_source_rgb(*GOLD)
    c.fill()
    if fletch:
        for side in (-1, 1):
            base = (nock[0] + ux * 18, nock[1] + uy * 18)
            c.new_path()
            c.move_to(*base)
            c.line_to(base[0] + ux * 60, base[1] + uy * 60)
            c.line_to(base[0] + ux * 6 + side * -uy * 12, base[1] + uy * 6 + side * ux * 12)
            c.close_path()
            c.set_source_rgb(*STRING)
            c.fill()


def head_profile(c, cx, cy, r, facing=1):
    """Head in profile facing `facing` (+1 right): skull, nose, jaw, beard mass."""
    f = facing
    pts = [(cx - f * r * 0.95, cy - r * 0.10), (cx - f * r * 0.70, cy - r * 0.85), (cx, cy - r * 1.05),
           (cx + f * r * 0.70, cy - r * 0.75), (cx + f * r * 0.92, cy - r * 0.20),
           (cx + f * r * 1.12, cy + r * 0.12),  # nose tip
           (cx + f * r * 0.90, cy + r * 0.32), (cx + f * r * 0.92, cy + r * 0.55),
           (cx + f * r * 0.70, cy + r * 0.95),  # chin (beard)
           (cx + f * r * 0.10, cy + r * 1.00), (cx - f * r * 0.35, cy + r * 0.70), (cx - f * r * 0.80, cy + r * 0.45)]
    blob(c, pts)
    # beard shading
    c.new_path()
    c.move_to(cx + f * r * 0.92, cy + r * 0.50)
    c.curve_to(cx + f * r * 0.80, cy + r * 0.95, cx + f * r * 0.20, cy + r * 1.00, cx - f * r * 0.20, cy + r * 0.55)
    c.curve_to(cx + f * r * 0.20, cy + r * 0.45, cx + f * r * 0.55, cy + r * 0.40, cx + f * r * 0.92, cy + r * 0.50)
    c.set_source_rgb(*CLAY_DARK)
    c.fill()
    # eye
    c.arc(cx + f * r * 0.62, cy - r * 0.08, r * 0.07, 0, 2 * math.pi)
    c.set_source_rgb(*LINE)
    c.fill()
    # ear
    c.arc(cx - f * r * 0.15, cy + r * 0.05, r * 0.16, 0, 2 * math.pi)
    c.set_source_rgb(*CLAY_DARK)
    c.fill()
    return (cx + f * r * 1.12, cy + r * 0.12), (cx + f * r * 0.55, cy + r * 0.85)  # nose tip, jaw point


def fist_on_grip(c, grip, facing=1, s=1.0):
    """Bow hand: relaxed fist around the grip, knuckles toward the viewer."""
    gx, gy = grip
    blob(c, [(gx - 30 * s, gy - 34 * s), (gx + 18 * s, gy - 40 * s), (gx + 34 * s, gy - 10 * s),
             (gx + 30 * s, gy + 36 * s), (gx - 6 * s, gy + 44 * s), (gx - 36 * s, gy + 20 * s)])
    c.set_source_rgb(*LINE)
    c.set_line_width(2)
    for k in range(3):
        y = gy - 18 * s + k * 18 * s
        c.move_to(gx - 6 * s, y)
        c.line_to(gx + 26 * s, y + 2 * s)
        c.stroke()


def hook_hand(c, nock, facing=1, s=1.0):
    """Drawing hand at anchor: back of the hand to the viewer, three fingers hooked on the string
    (index above the nock, middle and ring below), thumb and little finger tucked."""
    nx, ny = nock
    f = facing
    # palm/back of hand sits behind the string (away from the target)
    blob(c, [(nx - f * 18 * s, ny - 48 * s), (nx - f * 70 * s, ny - 40 * s), (nx - f * 92 * s, ny + 6 * s),
             (nx - f * 78 * s, ny + 58 * s), (nx - f * 26 * s, ny + 66 * s), (nx - f * 8 * s, ny + 20 * s)])
    # three fingers curling over the string: one above the nock, two below
    for dy in (-26, 18, 44):
        limb(c, (nx - f * 30 * s, ny + dy * s), (nx + f * 6 * s, ny + dy * s + 4 * s), 12 * s, 10 * s)
    # wrist
    limb(c, (nx - f * 80 * s, ny + 20 * s), (nx - f * 140 * s, ny + 30 * s), 26 * s, 30 * s)


def save(s, name):
    p = os.path.join(OUT, name)
    s.write_to_png(p)
    print(p)


def plate_01_pull():
    """Side view facing right, low camera, knees up: full draw against the gale."""
    s, c = new()
    sky(c, 0.60)
    ridge(c, [(0, 1290), (300, 1250), (620, 1310), (1056, 1270)])
    f = 1
    head_c, r = (430, 520), 78
    # geometry of the face first (not drawn yet)
    nose = (head_c[0] + f * r * 1.12, head_c[1] + r * 0.12)
    jaw = (head_c[0] + f * r * 0.55, head_c[1] + r * 0.85)
    nock = (nose[0] + 4, jaw[1] - 6)           # string on the nose tip, nock under the jaw line
    grip = (880, nock[1] + 30)                 # bow hand at shoulder height, a little below the arrow
    shoulder_bow, shoulder_draw = (470, 690), (400, 700)
    # drawing arm (far side): elbow straight back in line with the arrow, hand hooked under the far jaw
    elbow = (nock[0] - 300, nock[1] - 4)
    limb(c, shoulder_draw, elbow, 40, 34)
    limb(c, elbow, (nock[0] - f * 120, nock[1] + 26), 32, 26)
    hook_hand(c, nock, f)
    # torso, hips, legs
    blob(c, [(360, 660), (500, 650), (540, 760), (520, 980), (500, 1110), (370, 1120), (340, 960), (330, 780)])
    limb(c, (440, 1080), (470, 1420), 60, 46)   # front leg
    limb(c, (390, 1080), (330, 1420), 60, 46)   # back leg, braced
    limb(c, (420, 640), (430, 600), 34, 32)     # neck
    head_profile(c, *head_c, r, f)              # near side of the face covers the back of the drawing hand
    # the three hooked fingertips show just past the chin, on the string
    for dy in (-26, 18, 44):
        limb(c, (nock[0] - 10, nock[1] + dy), (nock[0] + 6, nock[1] + dy + 4), 11, 10)
    tips = bow(c, grip, 470, 120, f)
    string(c, tips[0], nock, tips[1])
    arrow(c, nock, (grip[0] + 70, grip[1] - 30))
    # bow arm (near side): straight, shoulder down, elbow turned out
    limb(c, shoulder_bow, (grip[0] - 30, grip[1] - 6), 40, 26)
    fist_on_grip(c, grip, f)
    save(s, "plate_01_pull.png")


def plate_02_hold():
    """Tight side profile at anchor: head, string on the nose, hand under the jaw."""
    s, c = new()
    g = cairo.LinearGradient(0, 0, W, 0)
    g.add_color_stop_rgb(0, 0.09, 0.09, 0.10)
    g.add_color_stop_rgb(1, 0.20, 0.16, 0.10)
    c.set_source(g)
    c.paint()
    f, r = 1, 300
    head_c = (480, 640)
    nose = (head_c[0] + f * r * 1.12, head_c[1] + r * 0.12)
    jaw = (head_c[0] + f * r * 0.55, head_c[1] + r * 0.85)
    nock = (nose[0] + 2, jaw[1] - 10)
    hook_hand(c, nock, f, s=3.0)                # far-side hand, mostly hidden by the jaw
    blob(c, [(160, 1584), (200, 1060), (420, 900), (640, 1000), (720, 1584)])  # neck and shoulder
    head_profile(c, *head_c, r, f)
    for dy in (-26, 18, 44):
        limb(c, (nock[0] - 30, nock[1] + dy * 3), (nock[0] + 18, nock[1] + dy * 3 + 12), 33, 30)
    # this close the string is nearly straight: on the nose tip, the lips and the chin
    string(c, (nose[0] + 2, -10), nock, (nose[0] + 2, H + 10))
    arrow(c, nock, (W + 200, nock[1] - 12))
    save(s, "plate_02_hold.png")


def plate_03_aim():
    """Over the drawing shoulder, looking down the shaft at the far disc."""
    s, c = new()
    sky(c, 0.40)
    ridge(c, [(0, 980), (220, 900), (560, 1000), (1056, 940)], shade=(0.10, 0.10, 0.10))
    # far cliff and disc (arrow tip sits on it)
    disc = (760, 520)
    c.arc(*disc, 70, 0, 2 * math.pi)
    c.set_source_rgb(*GOLD)
    c.fill()
    # back of head and shoulders, large in the lower left, seen from behind and to the right
    blob(c, [(0, 1080), (210, 1000), (470, 1060), (560, 1240), (520, 1584), (0, 1584)])  # shoulders/back
    blob(c, [(250, 820), (340, 760), (430, 800), (450, 920), (410, 1010), (300, 1020), (240, 940)])  # back of head
    # arrow from the nock at the jaw toward the disc; nock just right of the jaw, at cheek height
    nock = (470, 935)
    arrow(c, nock, (disc[0] - 30, disc[1] + 18))
    # string: near-vertical line through the nock, bowing toward the far bow limbs
    string(c, (650, 120), nock, (640, 1584))
    hook_hand(c, nock, 1, s=1.7)
    # bow arm reaching to the far bow, bow upright at the disc's left
    grip = (690, 560)
    limb(c, (470, 1070), (grip[0] - 20, grip[1] + 10), 70, 26)
    bow(c, grip, 520, 70, 1, width=18)
    fist_on_grip(c, grip, 1, 0.8)
    save(s, "plate_03_aim.png")


def plate_04_release():
    """Side view a split second after release: bow rolled forward in an open hand,
    drawing hand flown back past the ear, arrow just clear and flexing in an S."""
    s, c = new()
    sky(c, 0.60)
    ridge(c, [(0, 1290), (300, 1250), (620, 1310), (1056, 1270)])
    f = 1
    head_c, r = (400, 520), 78
    blob(c, [(330, 660), (470, 650), (510, 760), (490, 980), (470, 1110), (340, 1120), (310, 960), (300, 780)])
    limb(c, (410, 1080), (440, 1420), 60, 46)
    limb(c, (360, 1080), (300, 1420), 60, 46)
    limb(c, (390, 640), (400, 600), 34, 32)
    nose, jaw = head_profile(c, *head_c, r, f)
    # drawing hand has flown back past the ear, fingers open
    sd = (370, 700)
    elbow = (150, 640)
    hand = (240, 590)
    limb(c, sd, elbow, 40, 34)
    limb(c, elbow, hand, 32, 26)
    for k in range(3):
        limb(c, hand, (hand[0] + 50, hand[1] - 30 + k * 18), 10, 8)
    # bow arm straight; bow rolled forward (top limb tipped toward the target) in an open hand
    grip = (850, 650)
    c.save()
    c.translate(*grip)
    c.rotate(math.radians(14))
    c.translate(-grip[0], -grip[1])
    tips = bow(c, grip, 470, 40, f)
    string(c, tips[0], (grip[0] - 12, grip[1]), tips[1])  # string at brace, straight
    c.restore()
    limb(c, (440, 690), (grip[0] - 30, grip[1] - 6), 40, 26)
    limb(c, (grip[0] - 6, grip[1] - 4), (grip[0] + 30, grip[1] - 28), 14, 10)  # open fingers, not gripping
    # arrow already clear of the bow, flexing in a slight S
    c.new_path()
    x0, y0 = grip[0] + 20, grip[1] - 34
    c.move_to(x0, y0)
    c.curve_to(x0 + 60, y0 - 16, x0 + 120, y0 + 16, x0 + 190, y0)
    c.set_source_rgb(0.02, 0.02, 0.02)
    c.set_line_width(9)
    c.stroke()
    save(s, "plate_04_release.png")


if __name__ == "__main__":
    plate_01_pull()
    plate_02_hold()
    plate_03_aim()
    plate_04_release()
