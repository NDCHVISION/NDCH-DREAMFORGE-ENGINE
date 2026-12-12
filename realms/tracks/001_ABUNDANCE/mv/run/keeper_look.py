"""Recolour the REALMS keeper (Mixamo Alex, keeper.glb) to the 001 look (ANIME_LOOK.md §3-4).

Reads freq/circuit/keeper.glb (git-ignored, from bind.mjs) and writes freq/circuit/keeper_look.png (also git-ignored:
it is derived from Mixamo's texture). The scene uses it when present.

It also writes freq/circuit/keeper_hide.json: the triangles of Alex's aviator sunglasses and earphone cord, which the
scene collapses (a keeper at work in a glasshouse at dawn wears neither; with them his face read as a black band).

Each texel is labelled by the body part its triangles are skinned to, then recoloured to the palette while keeping
the texture's own light and shade: deep brown skin with warm undertones, a waxed charcoal work jacket (two stops under the skin, so it never reads as bare skin),
olive trousers, brown boots, a deep brown cap. Usage: python3 -I keeper_look.py [repo_root]
"""
import json, struct, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[5]
GLB = ROOT / 'freq/circuit/keeper.glb'
OUT = ROOT / 'freq/circuit/keeper_look.png'
HIDE = ROOT / 'freq/circuit/keeper_hide.json'

PALETTE = {                     # lit colour of each part (sRGB); the texture's value pattern rides on top
    'skin': (104, 62, 40),      # deep brown, warm undertone (red-brown shade, never grey)
    'jacket': (54, 52, 47),       # waxed charcoal work canvas: two stops darker than the skin so the jacket never reads as bare skin (look pass Dec 9)
    'trousers': (72, 74, 54),     # olive drab, worn  # olive
    'boots': (74, 48, 34),      # brown #4A3022
    'cap': (62, 40, 28),        # deep brown #3E281C
    'shirt': (238, 232, 218),   # cream, where the texture shows a light collar or cuff
}
LIGHT = 0.55   # jacket texels brighter than this are painted as the cream shirt (collar, cuffs)

def part_of(bone):
    b = bone.lower()
    if 'head' in b or 'neck' in b or 'eye' in b: return 'head'
    if 'hand' in b or 'thumb' in b or 'index' in b or 'middle' in b or 'ring' in b or 'pinky' in b: return 'hand'
    if 'foot' in b or 'toe' in b: return 'boots'
    if 'leg' in b or b.endswith('hips'): return 'trousers'
    return 'jacket'

def acc(j, binb, i):
    a = j['accessors'][i]; bv = j['bufferViews'][a['bufferView']]
    n = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]
    dt = {5126: np.float32, 5125: np.uint32, 5123: np.uint16, 5121: np.uint8}[a['componentType']]
    off = bv.get('byteOffset', 0) + a.get('byteOffset', 0); stride = bv.get('byteStride')
    item = np.dtype(dt).itemsize * n
    if stride and stride != item:
        raw = np.frombuffer(binb, np.uint8, a['count'] * stride, off).reshape(a['count'], stride)[:, :item].copy()
        return raw.view(dt).reshape(a['count'], n)
    return np.frombuffer(binb, dt, a['count'] * n, off).reshape(a['count'], n)

def main():
    b = GLB.read_bytes(); jl = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + jl]); binb = b[20 + jl + 8:]
    joints = [j['nodes'][k]['name'] for k in j['skins'][0]['joints']]
    img_i = j['textures'][j['materials'][0]['pbrMetallicRoughness']['baseColorTexture']['index']]['source']
    bv = j['bufferViews'][j['images'][img_i]['bufferView']]
    import io
    tex = Image.open(io.BytesIO(binb[bv.get('byteOffset', 0): bv.get('byteOffset', 0) + bv['byteLength']])).convert('RGB')
    W, H = tex.size
    labels = {k: Image.new('L', (W, H), 0) for k in ('head', 'hand', 'boots', 'trousers', 'jacket')}
    draws = {k: ImageDraw.Draw(v) for k, v in labels.items()}
    for mesh in j['meshes']:
        for pr in mesh['primitives']:
            at = pr['attributes']; uv = acc(j, binb, at['TEXCOORD_0']); J = acc(j, binb, at['JOINTS_0']); Wt = acc(j, binb, at['WEIGHTS_0']).astype(np.float32)
            if Wt.max() > 1.5: Wt = Wt / 255.0
            idx = acc(j, binb, pr['indices']).reshape(-1) if 'indices' in pr else np.arange(len(uv))
            dom = [part_of(joints[J[v][int(np.argmax(Wt[v]))]]) for v in range(len(uv))]
            for t in range(0, len(idx), 3):
                a, c, d = idx[t:t + 3]; parts = [dom[a], dom[c], dom[d]]; p = max(set(parts), key=parts.count)
                draws[p].polygon([(uv[v][0] * W, uv[v][1] * H) for v in (a, c, d)], fill=255)
    src = np.asarray(tex).astype(np.float32) / 255.0
    lum = src @ np.array([0.3, 0.59, 0.11], np.float32)
    r, g, bb = src[..., 0], src[..., 1], src[..., 2]
    skinny = (r > g * 1.08) & (g > bb * 0.95) & (lum > 0.25)        # Alex's own skin texels (face, ears, hands)
    out = src.copy()
    def paint(mask, key, gain=0.9):
        if not mask.any(): return
        m = lum[mask].mean() or 1e-3
        shade = np.clip((lum / m) ** gain, 0.45, 1.5)                  # keep the folds, seams and features
        col = np.array(PALETTE[key], np.float32) / 255.0
        out[mask] = (col[None, :] * shade[mask][:, None])
    L = {k: np.asarray(v) > 127 for k, v in labels.items()}
    paint(L['head'] & skinny, 'skin', 0.7); paint(L['hand'] & skinny, 'skin', 0.7)
    paint(L['head'] & ~skinny, 'cap'); paint(L['hand'] & ~skinny, 'boots')
    light = lum > LIGHT
    paint(L['jacket'] & ~skinny & ~light, 'jacket', 1.15); paint(L['jacket'] & light & ~skinny, 'shirt', 0.4); paint(L['jacket'] & skinny, 'skin', 0.7)
    paint(L['trousers'], 'trousers', 1.1); paint(L['boots'], 'boots', 1.1)
    Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8)).save(OUT)
    HIDE.write_text(json.dumps(hidden_triangles(j, binb, joints)))
    print(OUT, {k: int(v.sum()) for k, v in L.items()}, 'skin texels', int(skinny.sum()))

def hidden_triangles(j, binb, joints):
    """Shells (welded connected components) skinned to the head that are the sunglasses or the earphone cord.
    Bind pose, centimetres, +z forward: lenses, frame, bridge and pads sit in front of the eyes (z >= 10.1 within the
    eye band), the arms run back along the temples (|x| >= 6.2), the cord hangs by the left ear."""
    pr = j['meshes'][0]['primitives'][0]; at = pr['attributes']
    P = acc(j, binb, at['POSITION']).astype(float); J = acc(j, binb, at['JOINTS_0']); Wt = acc(j, binb, at['WEIGHTS_0']).astype(float)
    tri = acc(j, binb, pr['indices']).reshape(-1, 3) if 'indices' in pr else np.arange(len(P)).reshape(-1, 3)
    key, wid = {}, np.zeros(len(P), int)
    for i, p in enumerate(np.round(P, 3)): wid[i] = key.setdefault(tuple(p), len(key))
    par = list(range(len(key)))
    def f(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    for a, b, c in wid[tri]: ra = f(a); par[f(b)] = ra; par[f(c)] = ra
    comp = np.array([f(wid[t[0]]) for t in tri]); hide = []
    for c in np.unique(comp):
        m = np.where(comp == c)[0]; pts = P[tri[m].reshape(-1)]; lo, hi = pts.min(0), pts.max(0)
        if not all('Head' in joints[J[v][int(np.argmax(Wt[v]))]] for v in tri[m[:20]].reshape(-1)): continue
        band = lo[1] >= 161 and hi[1] <= 166.5
        glasses = band and (lo[2] >= 10.1 or min(abs(lo[0]), abs(hi[0])) >= 6.2)
        cord = hi[0] <= -5.9 and hi[2] < 3 and lo[1] > 151 and hi[1] < 166
        if glasses or cord: hide.extend(int(t) for t in m)
    return sorted(hide)

if __name__ == '__main__':
    main()
