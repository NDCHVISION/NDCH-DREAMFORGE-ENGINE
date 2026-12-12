"""REALMS 003 wardrobe for the keeper (Mixamo Alex, keeper.glb): the scholar at work.

Same man as 001, dressed for the observatory: no cap: a Caesar cut with a low fade (painted on the scalp texels), a deep navy knit over a cream
collar, charcoal trousers, dark brown boots. Writes freq/circuit/keeper3_look.png and keeper3_hide.json (both git-ignored:
derived from Mixamo's texture and mesh). The hide list is 001's (sunglasses, earphone cord) plus the cap's shells:
brim, crown, button and the back strap, found the same way (welded components skinned to the head, bind pose, cm).

    python3 -I realms/tracks/003_INFINITE_MIND/mv/run/keeper3_look.py      (from the repository root)
"""
import sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT / 'realms/tracks/001_ABUNDANCE/mv/run'))
import keeper_look as K

K.OUT = ROOT / 'freq/circuit/keeper3_look.png'
K.HIDE = ROOT / 'freq/circuit/keeper3_hide.json'
ROUGH = ROOT / 'freq/circuit/keeper3_rough.png'   # git-ignored too
WAVES = ROOT / 'realms/tracks/003_INFINITE_MIND/mv/ref/keeper3_waves_disc.png'   # the owner's hair swatch (ChatGPT, Dec 10)
# Alex's vest back is pale grey, which the 0.55 shirt test painted cream: in 003 the knit reads as a white jacket with a
# navy patch from behind (first PC render, 1:38). Only near-white texels (true collar and cuffs) stay cream here.
K.LIGHT = 0.86
K.PALETTE.update({
    'jacket': (34, 40, 58),     # deep navy knit: three stops under the skin, cool against the warm lamplight
    'trousers': (52, 49, 46),   # charcoal wool
    'boots': (52, 34, 24),      # dark brown leather
    'cap': (50, 35, 27),        # the head's non-skin texels (brows, lids, lashes): deep brown, so the eyes stay clear; the scalp under the cap is skin (a shaved head)
})
_base = K.hidden_triangles

def hidden_triangles(j, binb, joints):
    hide = set(_base(j, binb, joints))
    pr = j['meshes'][0]['primitives'][0]; at = pr['attributes']
    P = K.acc(j, binb, at['POSITION']).astype(float); J = K.acc(j, binb, at['JOINTS_0']); Wt = K.acc(j, binb, at['WEIGHTS_0']).astype(float)
    tri = K.acc(j, binb, pr['indices']).reshape(-1, 3) if 'indices' in pr else np.arange(len(P)).reshape(-1, 3)
    key, wid = {}, np.zeros(len(P), int)
    for i, p in enumerate(np.round(P, 3)): wid[i] = key.setdefault(tuple(p), len(key))
    par = list(range(len(key)))
    def f(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    for a, b, c in wid[tri]: ra = f(a); par[f(b)] = ra; par[f(c)] = ra
    comp = np.array([f(wid[t[0]]) for t in tri])
    for c in np.unique(comp):
        m = np.where(comp == c)[0]; pts = P[tri[m].reshape(-1)]; lo, hi = pts.min(0), pts.max(0)
        if not all('Head' in joints[J[v][int(np.argmax(Wt[v]))]] for v in tri[m[:20]].reshape(-1)): continue
        if len(m) > 5000: continue                                   # the head itself
        brim = lo[1] >= 165.5 and hi[2] >= 16                         # the peak, out over the brow
        crown = hi[1] >= 176.0                                        # the crown and its button, above the scalp
        strap = hi[2] <= -5 and lo[1] >= 163 and hi[1] <= 166 and (hi[0] - lo[0]) > 7   # the back strap
        if brim or crown or strap: hide.update(int(t) for t in m)
    return sorted(hide)

K.hidden_triangles = hidden_triangles

# The haircut: a Caesar with a low fade. A short, even crop on top (the same length all over, brushed forward) with a
# straight front line-up and squared temple corners, fading to skin down the sides and back: dense above the temple
# line, gone just above the ear and the nape. It is painted on the scalp's own texels, so it moves and lights with the head.
HAIR = (17, 14, 13)             # near-black, a touch warm
def head_positions(j, binb, joints, W, H):
    """Bind-pose position (cm) of each head-skin texel: the largest welded shell skinned to the head, rasterised in UV."""
    pr = j['meshes'][0]['primitives'][0]; at = pr['attributes']
    P = K.acc(j, binb, at['POSITION']).astype(float); J = K.acc(j, binb, at['JOINTS_0']); Wt = K.acc(j, binb, at['WEIGHTS_0']).astype(float)
    UV = K.acc(j, binb, at['TEXCOORD_0']).astype(float)
    tri = K.acc(j, binb, pr['indices']).reshape(-1, 3) if 'indices' in pr else np.arange(len(P)).reshape(-1, 3)
    key, wid = {}, np.zeros(len(P), int)
    for i, p in enumerate(np.round(P, 3)): wid[i] = key.setdefault(tuple(p), len(key))
    par = list(range(len(key)))
    def f(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    for a, b, c in wid[tri]: ra = f(a); par[f(b)] = ra; par[f(c)] = ra
    comp = np.array([f(wid[t[0]]) for t in tri])
    best = max((c for c in np.unique(comp)), key=lambda c: (all('Head' in joints[J[v][int(np.argmax(Wt[v]))]] for v in tri[comp == c][:20].reshape(-1)), int((comp == c).sum())))
    pos = np.full((H, W, 3), np.nan, np.float32)
    for t in tri[comp == best]:
        uv = UV[t] * [W, H]; x0, y0 = np.floor(uv.min(0)).astype(int); x1, y1 = np.ceil(uv.max(0)).astype(int)
        xs, ys = np.meshgrid(np.arange(max(x0, 0), min(x1 + 1, W)), np.arange(max(y0, 0), min(y1 + 1, H)))
        px = np.stack([xs + .5, ys + .5], -1).reshape(-1, 2); a, b, c = uv
        d = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(d) < 1e-9: continue
        l1 = ((b[1] - c[1]) * (px[:, 0] - c[0]) + (c[0] - b[0]) * (px[:, 1] - c[1])) / d
        l2 = ((c[1] - a[1]) * (px[:, 0] - c[0]) + (a[0] - c[0]) * (px[:, 1] - c[1])) / d
        l3 = 1 - l1 - l2; ok = (l1 >= -.02) & (l2 >= -.02) & (l3 >= -.02)
        q = px[ok].astype(int); pos[q[:, 1], q[:, 0]] = (np.stack([l1, l2, l3], 1)[ok] @ P[t]).astype(np.float32)
    return pos

def smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)

def caesar(pos, seed=3):
    """Hair cover (0..1) per texel. Bind pose, cm, +y up, +z forward; the face looks down +z."""
    x, y, z = pos[..., 0], pos[..., 1], pos[..., 2]; ax = np.abs(x)
    front = np.clip((z - 2.0) / 7.0, 0, 1)                         # 0 over the ear and behind, 1 at the forehead
    # the line-up: straight across the forehead, a squared corner, then down the temple to the sideburn
    line = np.where(ax < 4.6, 171.3, np.where(ax < 5.6, 171.3 - (ax - 4.6) * 2.2, 169.1))   # forehead and temple corner
    line = np.where(z < 7.5, np.minimum(line, 169.1 - smooth(7.5, 3.0, z) * 3.6), line)       # temple to sideburn
    top = smooth(line - 0.12, line + 0.12, y)                      # crisp edge where the barber lined it up
    # the fade: sides and back go from skin just above the ear and nape to full by the temple band
    lo = np.where(z > 0.5, 164.9, 164.9 - smooth(0.5, -5.0, z) * 3.6)   # above the ear, dropping to the nape
    hi = lo + 3.2
    fade = smooth(lo, hi, y)
    side = 1 - front                                               # the fade lives on the sides and back
    cover = np.where(front > 0.55, top, np.minimum(np.maximum(top, side * fade), np.where(z > 2, top + side * fade, 1)))
    cover = np.where(np.isnan(y), 0, cover)
    rng = np.random.default_rng(seed); grain = rng.random(cover.shape).astype(np.float32)
    stub = np.clip((cover - grain * 0.9) / 0.1, 0, 1)            # in the fade the cover breaks into stubble, not a blur
    return np.where(cover > 0.97, 1.0, np.where(cover < 0.03, 0.0, stub)).astype(np.float32), grain

_main = K.main
def main():
    _main()
    from PIL import Image
    b = K.GLB.read_bytes(); jl = K.struct.unpack('<I', b[12:16])[0]; j = K.json.loads(b[20:20 + jl]); binb = b[20 + jl + 8:]
    joints = [j['nodes'][k]['name'] for k in j['skins'][0]['joints']]
    img = Image.open(K.OUT).convert('RGB'); W, H = img.size; out = np.asarray(img).astype(np.float32) / 255
    pos = head_positions(j, binb, joints, W, H); cover, grain = caesar(pos)
    from PIL import ImageFilter                                     # bleed past the UV seams, so no skin line shows where islands meet
    full = np.asarray(Image.fromarray(((cover > .97) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(7))) > 127
    cover = np.where(full & np.isnan(pos[..., 1]), 1.0, cover).astype(np.float32)
    # even skin tone round the eyes and cheeks: Alex's texture has dark, greyish sockets that the skin test leaves out, so
    # they took the brow colour and read as heavy dark patches. Face texels there that are not lashes or brows (not near
    # black in the source) get the skin colour with the source's own shading, kept a touch deeper than the cheek.
    import io
    bv = j['bufferViews'][j['images'][0]['bufferView']]; o = bv.get('byteOffset', 0)
    src = np.asarray(Image.open(io.BytesIO(binb[o:o + bv['byteLength']])).convert('RGB').resize((W, H))).astype(np.float32) / 255
    sl = src @ np.array([.3, .59, .11], np.float32)
    y = pos[..., 1]
    r_, g_, b_ = src[..., 0], src[..., 1], src[..., 2]
    skinny = (r_ > g_ * 1.08) & (g_ > b_ * 0.95) & (sl > 0.25)          # the same skin test keeper_look uses
    face = ~np.isnan(y) & (y > 155.0) & (y < 172.5) & (cover < 0.05)
    ref = float(np.median(sl[face & skinny])) if (face & skinny).any() else .4
    patch = face & (~skinny | (sl < 0.9 * ref)) & (sl > 0.55 * ref)                       # leave lashes, brows, nostrils and lips their own dark
    skin = np.array(K.PALETTE['skin'], np.float32) / 255
    sh = np.clip((sl / ref) ** 0.5, 0.84, 1.1) * 0.96
    out = np.where(patch[..., None], skin[None, None, :] * sh[..., None], out)
    print('evened face texels', int(patch.sum()))
    lum = out @ np.array([.3, .59, .11], np.float32)
    shade = np.clip((lum / max(float(np.nanmean(lum[cover > .5])) if (cover > .5).any() else .2, 1e-3)) ** .5, .7, 1.3)
    hair = np.array(HAIR, np.float32) / 255 * (shade * (0.8 + 0.4 * grain))[..., None]   # short coils: a fine light/dark grain
    if WAVES.exists():
        # 360 waves brushed into the crop: the owner's ChatGPT hair swatch (a top-down disc of waves) projected onto the scalp
        # around the crown, front of the head at the top of the disc. The swatch sets the light and dark of the grooves.
        d = np.asarray(Image.open(WAVES).convert('L')).astype(np.float32) / 255; R = d.shape[0] / 2 - 1
        v = np.nan_to_num(pos) - np.array([0, 166.0, 0.5], np.float32); n = np.linalg.norm(v, axis=-1) + 1e-6
        th = np.arccos(np.clip(v[..., 1] / n, -1, 1)); ph = np.arctan2(v[..., 0], v[..., 2])
        rho = np.clip(th / np.radians(115), 0, 1) * R
        u = np.clip(R + rho * np.sin(ph), 0, 2 * R).astype(int); w = np.clip(R - rho * np.cos(ph), 0, 2 * R).astype(int)
        g = d[w, u]; g = g / max(float(np.median(g[cover > .5])) if (cover > .5).any() else .2, 1e-3)
        hair = np.array(HAIR, np.float32) / 255 * (shade * np.clip(g, .35, 2.4) ** 1.4 * (0.9 + 0.2 * grain))[..., None]
    out = out * (1 - cover[..., None]) + hair * cover[..., None]
    Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8)).save(K.OUT)
    # roughness map (green channel, times the material's roughness of 1): skin and cloth at 0.62 as before, the hair
    # matte (0.96) so the crop reads as hair, not a polished dome
    rough = 0.62 + (0.96 - 0.62) * cover
    g = (np.clip(rough, 0, 1) * 255).astype(np.uint8); Image.fromarray(np.stack([g, g, g], -1)).save(ROUGH)
    print('caesar texels', int((cover > .5).sum()))

main()
