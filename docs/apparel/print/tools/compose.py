"""Build print-ready SVG + PNG files for the four locked designs."""
import re
import sys

import numpy as np

from typeset import arc, cap_height, line
from vectorize import vectorize

CREAM, GOLD, RUST, OLIVE, TERRA = "#F2EBDD", "#C6A94F", "#B5562E", "#7A7D5A", "#C0643F"
PRINT_W, PRINT_H = 3600, 4800  # 12 x 16 in at 300 dpi (Printful DTG front, Comfort Colors 1717)
MARK_D = open("ndch_mark.d").read()


def bbox(label, keep):
    ys, xs = np.nonzero(np.isin(label, keep))
    return xs.min() / 2, ys.min() / 2, xs.max() / 2, ys.max() / 2  # vectorize upsamples x2


def sonnara_wordmark(cx, top, height):
    """SONNARA (cream) + '91 (gold) on one line, from the V12 vector master."""
    s = open("/home/claude/stop-shop-91/logo/sonnara_91_v12.svg").read()
    son = re.search(r'(<g transform="translate\(138\.78 670\)[^>]*>)(.*?)</g>', s, re.S).group(2)
    n91 = re.search(r'<g transform="translate\(425\.3 810\)[^>]*>(.*?)</g>', s, re.S).group(1)
    # native: SONNARA 745 x 104 units, '91 ~ 204 x 100 units
    k = height / 104
    gap = 34
    w91 = 204 * 1.0 * (104 / 100)
    total = 745 + gap + w91
    x0 = cx - total * k / 2
    return (f'<g transform="translate({x0:.2f} {top:.2f}) scale({k:.5f})">'
            f'<g transform="scale(1.004618938 1.04)" fill="{CREAM}" fill-rule="evenodd">{son}</g>'
            f'<g transform="translate({745 + gap} 0) scale(1.04)" fill="{GOLD}" fill-rule="evenodd">{n91}</g></g>')


def ndch_imprint(cx, top, height):
    """NDCH mark + NDCH GOLDEN STUDIOS, gold, one line."""
    k = height / 447
    mw = 512 * k
    size = height * 0.62
    tw = line("NDCH GOLDEN STUDIOS", "bitter", size, 0, 0, 0.12)[1]
    gap = height * 0.35
    total = mw + gap + tw
    x0 = cx - total / 2
    d, _ = line("NDCH GOLDEN STUDIOS", "bitter", size, x0 + mw + gap + tw / 2,
                top + height / 2 + cap_height("bitter", size) / 2, 0.12)
    return (f'<path fill="{GOLD}" transform="translate({x0:.2f} {top:.2f}) scale({k:.5f})" d="{MARK_D}"/>'
            f'<path fill="{GOLD}" d="{d}"/>')


def svg_doc(w, h, body, bg=None):
    bgr = f'<rect width="{w}" height="{h}" fill="{bg}"/>' if bg else ""
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{bgr}{body}</svg>'


def layers_svg(layers):
    return "".join(f'<path fill="{c}" fill-rule="evenodd" d="{d}"/>' for c, d in layers)


def place(art_svg, x0, y0, x1, y1, width_in, top_in=1.0):
    """Scale art box to width_in inches, centered, top margin top_in, on the 12x16 print canvas."""
    k = min(width_in * 300 / (x1 - x0), 12.5 * 300 / (y1 - y0))  # never taller than 12.5 in
    tx = PRINT_W / 2 - (x0 + x1) / 2 * k
    ty = top_in * 300 - y0 * k
    assert (y1 - y0) * k + top_in * 300 <= PRINT_H, "art too tall for print area"
    return f'<g transform="translate({tx:.2f} {ty:.2f}) scale({k:.5f})">{art_svg}</g>', k


# ---------------- designs ----------------

def floorplan():
    w, h, L, lab = vectorize("src/floorplan.png", [
        (None, ["#2A2A2B", "#5A544F"]), (CREAM, ["#F6EDDE", "#C8C3B6"]), (RUST, ["#B1572F"])])
    x0, y0, x1, y1 = bbox(lab, [1, 2])
    cx = (x0 + x1) / 2
    size = 74
    t, tw = line("THE ART OF LEAVING EARLY.", "archivo", size, cx, 0, 0.02)
    # fit headline to plan width
    size *= (x1 - x0) / tw
    base = y1 + 70 + cap_height("archivo", size)
    t, _ = line("THE ART OF LEAVING EARLY.", "archivo", size, cx, base, 0.02)
    wm_top = base + 70
    wm_h = 44
    body = layers_svg(L) + f'<path fill="{CREAM}" d="{t}"/>' + sonnara_wordmark(cx, wm_top, wm_h)
    return body, (x0, y0, x1, wm_top + wm_h), 11.0


def filmstrip():
    w, h, L, lab = vectorize("src/filmstrip.png", [
        (None, ["#292828", "#574B38"]), (OLIVE, ["#858657", "#7A7A4E"]), (TERRA, ["#BE603A"]),
        (CREAM, ["#F1DEBE"])])
    x0, y0, x1, y1 = bbox(lab, [1, 2, 3])
    cx = (x0 + x1) / 2
    size = 80
    t, tw = line("MEMORIES NEVER UPLOADED.", "archivo", size, cx, 0, 0.02)
    size *= (x1 - x0) * 0.86 / tw
    base = y1 + 70 + cap_height("archivo", size)
    t, _ = line("MEMORIES NEVER UPLOADED.", "archivo", size, cx, base, 0.02)
    wm_top = base + 60
    wm_h = 46
    body = layers_svg(L) + f'<path fill="{CREAM}" d="{t}"/>' + sonnara_wordmark(cx, wm_top, wm_h)
    return body, (x0, y0, x1, wm_top + wm_h), 12.0


def seeds():
    w, h, L, lab = vectorize("src/seeds.png", [
        (None, ["#000000", "#42351D"]), (GOLD, ["#DCB14A", "#89713B"]), (CREAM, ["#F8ECD8", "#B3AB9B"])])
    x0, y0, x1, y1 = bbox(lab, [1, 2])
    cx = (x0 + x1) / 2
    # headline centered in the empty band between hand (ends y402) and seeds (start y550)
    s1 = 34 / cap_height("bitter900", 1)
    s2 = 54 / cap_height("bitter900", 1)
    l1, _ = line("THE SEEDS WERE NEVER", "bitter900", s1, cx, 424 + 34, 0.06)
    l2, _ = line("JUST SEEDS.", "bitter900", s2, cx, 424 + 34 + 16 + 54, 0.03)
    imp_top = y1 + 60
    imp_h = 40
    body = layers_svg(L) + f'<path fill="{CREAM}" d="{l1}{l2}"/>' + ndch_imprint(cx, imp_top, imp_h)
    return body, (x0, y0, x1, imp_top + imp_h), 10.5


def medallion(surname="JOHNSON", generation="III"):
    w, h, L, lab = vectorize("src/medallion.png", [
        (None, ["#000000", "#3D3119"]), (GOLD, ["#CEA848", "#826D3A"]), (CREAM, ["#F2E6D4", "#CEBD95"])])
    x0, y0, x1, y1 = bbox(lab, [1, 2])
    cx = 627
    top_txt, _ = arc(f"THE {surname} LEGACY", "bitter900", 42, cx, BAN_TOP_CY, BAN_TOP_R, 0.03)
    bot_txt, _ = arc(f"GENERATION {generation}", "bitter900", 46, cx, BAN_BOT_CY, BAN_BOT_R, 0.06, inside_bottom=True)
    # banner text is knocked out of the gold (shows the garment)
    mask = (f'<mask id="ko" maskUnits="userSpaceOnUse" x="0" y="0" width="{w}" height="{h}">'
            f'<rect width="{w}" height="{h}" fill="#fff"/><path fill="#000" d="{top_txt}{bot_txt}"/></mask>')
    body = f'<defs>{mask}</defs><g mask="url(#ko)">{layers_svg(L)}</g>'
    imp_top = y1 + 55
    imp_h = 40
    body += ndch_imprint(cx, imp_top, imp_h)
    return body, (x0, y0, x1, imp_top + imp_h), 11.0


BAN_TOP_CY, BAN_TOP_R = 955, 712
BAN_BOT_CY, BAN_BOT_R = 611, 466


def build(name, fn):
    body, (x0, y0, x1, y1), width_in = fn()
    g, k = place(body, x0, y0, x1, y1, width_in)
    open(f"out/{name}_print.svg", "w").write(svg_doc(PRINT_W, PRINT_H, g))
    pad = 40
    open(f"out/{name}_art.svg", "w").write(
        svg_doc(x1 - x0 + 2 * pad, y1 - y0 + 2 * pad,
                f'<g transform="translate({pad - x0:.2f} {pad - y0:.2f})">{body}</g>'))
    print(name, f"{(x1 - x0) * k / 300:.2f}in wide x {(y1 - y0) * k / 300:.2f}in tall")


if __name__ == "__main__":
    fns = {"floorplan": floorplan, "filmstrip": filmstrip, "seeds": seeds, "medallion": medallion}
    for n in sys.argv[1:] or fns:
        build(n, fns[n])
