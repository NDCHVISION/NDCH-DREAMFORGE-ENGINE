"""REALMS 003 wardrobe for the keeper (Mixamo Alex, keeper.glb): the scholar at work.

Same man as 001, dressed for the observatory: no cap (close-cropped black hair shows), a deep navy knit over a cream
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
K.main()
