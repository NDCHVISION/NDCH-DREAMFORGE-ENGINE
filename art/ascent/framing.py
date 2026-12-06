"""Framing check (DIRECTION rule 6): walk every frame's camera window and fail if a protected element leaves it.

Protected, per slide (boxes in slide pixels, from framing.json):
  - the set line: fully inside the frame for every frame between its VO start and the slide's end, with a 48 px margin
  - the emblem: fully inside the frame for at least 85% of the slide
  - each named figure or object: at least 90% of its box inside the frame for at least 85% of the slide
The check imports the render's own camera (to_plate) so it can never drift from what is rendered.

usage: python3 framing.py            exit 1 and a table if anything fails
"""
import sys, json, importlib.util
sys.argv = sys.argv[:1] + ['render.py']
spec = importlib.util.spec_from_file_location('r', 'render.py'); R = importlib.util.module_from_spec(spec); spec.loader.exec_module(R)
SPEC = json.load(open('framing.json'))
MARGIN = 48


def window(i, u):
    cx, cy, z, _ = R.to_plate(i, u)
    sx = lambda X: (cx + (X - R.W / 2) / z - R.LEFT) / R.K
    sy = lambda Y: (cy + (Y - R.H / 2) / z - R.TOP) / R.K
    return sx(MARGIN), sy(MARGIN), sx(R.W - MARGIN), sy(R.H - MARGIN)


def frac_in(box, win):
    a, b, c, d = box; x0, y0, x1, y1 = win
    return max(0, min(c, x1) - max(a, x0)) * max(0, min(d, y1) - max(b, y0)) / ((c - a) * (d - b))


fails = []
# the window (with parallax overscan) must stay inside the plate: no stretched edges
for i in range(5):
    for k in range(0, 101):
        cx, cy, z, par = R.to_plate(i, k / 100)
        hw, hh = R.W / 2 / z + par[0], R.H / 2 / z + par[1]
        if cx - hw < 0 or cx + hw > R.PW or cy - hh < 0 or cy + hh > R.PH:
            fails.append((i + 1, 'plate bounds', f'camera leaves the plate at {k / 100 * R.SL:.2f} s')); break
for i, s in enumerate(SPEC['slides']):
    n = int(R.SL * R.FPS)
    us = [k / n for k in range(n)]
    t_vo = R.VO_AT[i] / R.SL
    for k, u in enumerate(us):
        if s['text'] and u >= t_vo and frac_in(s['text'], window(i, u)) < 0.999:
            fails.append((i + 1, 'line', f'out of frame at {u * R.SL:.2f} s')); break
    for name, box in [('emblem', s['emblem'])] + list(s.get('keep', {}).items()):
        need = 0.999 if name == 'emblem' else 0.90
        ok = sum(frac_in(box, window(i, u)) >= need for u in us) / len(us)
        if ok < s.get('min_frac', {}).get(name, 0.85):
            fails.append((i + 1, name, f'in frame {ok * 100:.0f}% of the slide (needs {s.get("min_frac", {}).get(name, 0.85) * 100:.0f}%)'))
for f in fails:
    print(f'slide {f[0]:02d}  {f[1]:10s} {f[2]}')
print('framing:', 'FAIL' if fails else 'PASS')
sys.exit(1 if fails else 0)
