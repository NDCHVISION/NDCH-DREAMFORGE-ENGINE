#!/usr/bin/env python3
"""The TOLL cover shot: the film's own bell and sparks, caught on the strike, close and off balance.

    python3 art/anechoic-flip/blender/cover.py OUT.png [scale percent] [samples]
"""
import sys
from math import cos, radians, sin
from pathlib import Path

HERE = Path(__file__).resolve().parent
out = Path(sys.argv[1]).resolve(); pct = sys.argv[2] if len(sys.argv) > 2 else "100"; spp = sys.argv[3] if len(sys.argv) > 3 else "160"
sys.argv = ["toll.py", str(out.parent), pct, spp]
g = {"__file__": str(HERE / "toll.py"), "__name__": "toll"}
src = (HERE / "toll.py").read_text().split("\nfor w in WANT:", 1)[0]
src = src.replace("*burst(1, 84, 34)", "*burst(1, 170, 34)")                     # a fuller burst: this frame has to read at thumbnail size
exec(compile(src, "toll.py", "exec"), g)
import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

S, co, cam = g["S"], g["co"], g["cam"]
F = 3
S.frame_set(F + 10); g["sparks"](F)
for o, _, en in g["LAMPS"]:
    o.data.energy = en * 1.5
for name, k in (("key", 1.25), ("left", 1.9), ("under", 1.5), ("rim", 1.6)):
    S.objects[name].data.energy *= k
hit = g["HITS"][0][2]
aim = hit + Vector((.50, 0, .50)); D, el, az = 9.0, radians(-27), radians(-13)    # from below and from the spark side
co.location = aim + Vector((D * sin(az) * cos(el), -D * cos(az) * cos(el), D * sin(el)))
q = (aim - co.location).to_track_quat("-Z", "Y").to_matrix().to_4x4()
co.rotation_euler = (q @ Matrix.Rotation(radians(-7), 4, "Z")).to_euler()
cam.lens = 24.0 * D / 4.05
S.render.use_motion_blur = False
S.cycles.seed = 5
S.render.filepath = str(out); bpy.ops.render.render(write_still=True)
