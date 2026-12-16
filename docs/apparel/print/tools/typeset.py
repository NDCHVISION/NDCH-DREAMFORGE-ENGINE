"""Set text as vector outlines (no font dependency in the print file)."""
import math
from functools import lru_cache

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

GF = "/usr/share/fonts/truetype/google-fonts/ofl"
FONTS = {
    "archivo": (f"{GF}/archivoblack/ArchivoBlack-Regular.ttf", None),
    "anton": (f"{GF}/anton/Anton-Regular.ttf", None),
    "bitter": (f"{GF}/bitter/Bitter[wght].ttf", 800),
    "bitter900": (f"{GF}/bitter/Bitter[wght].ttf", 900),
    "montserrat": (f"{GF}/montserrat/Montserrat[wght].ttf", 700),
}


@lru_cache(None)
def font(name):
    path, wght = FONTS[name]
    f = TTFont(path)
    if wght and "fvar" in f:
        f = instancer.instantiateVariableFont(f, {"wght": wght})
    return f


def _glyphs(text, name, size, tracking):
    f = font(name)
    cmap, gs, hmtx = f.getBestCmap(), f.getGlyphSet(), f["hmtx"]
    upm = f["head"].unitsPerEm
    k = size / upm
    out, x = [], 0.0
    for ch in text:
        g = cmap.get(ord(ch))
        if g is None:
            g = cmap[ord("?")]
        adv = hmtx[g][0] * k
        out.append((g, x, adv))
        x += adv + tracking * size
    width = x - tracking * size
    return f, gs, k, out, width


def cap_height(name, size):
    f = font(name)
    os2 = f["OS/2"]
    ch = getattr(os2, "sCapHeight", 0) or f["head"].unitsPerEm * 0.7
    return ch * size / f["head"].unitsPerEm


def line(text, name, size, cx, baseline, tracking=0.0):
    """Centered single line. Returns (path_d, width)."""
    f, gs, k, gl, width = _glyphs(text, name, size, tracking)
    x0 = cx - width / 2
    pen = SVGPathPen(gs)
    for g, x, _ in gl:
        gs[g].draw(TransformPen(pen, (k, 0, 0, -k, x0 + x, baseline)))
    return pen.getCommands(), width


def arc(text, name, size, cx, cy, r, tracking=0.0, inside_bottom=False):
    """Text on a circle of radius r (to the baseline), centered at top (or bottom, reading left-right)."""
    f, gs, k, gl, width = _glyphs(text, name, size, tracking)
    pen = SVGPathPen(gs)
    for g, x, adv in gl:
        mid = x + adv / 2 - width / 2  # arc length offset from center
        a = mid / r
        if not inside_bottom:
            ang = -math.pi / 2 + a
            px, py = cx + r * math.cos(ang), cy + r * math.sin(ang)
            rot = a
        else:
            ang = math.pi / 2 - a
            px, py = cx + r * math.cos(ang), cy + r * math.sin(ang)
            rot = -a
        c, s = math.cos(rot), math.sin(rot)
        tx, ty = px - (adv / 2) * c, py - (adv / 2) * s
        gs[g].draw(TransformPen(pen, (c * k, s * k, s * k, -c * k, tx, ty)))
    return pen.getCommands(), width
