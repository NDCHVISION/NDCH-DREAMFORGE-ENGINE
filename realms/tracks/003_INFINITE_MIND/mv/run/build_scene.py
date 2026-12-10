"""Build freq/circuit/realms_003.html from realms_003.src.html, filling in the measured beats and downbeats.

    python3 -I realms/tracks/003_INFINITE_MIND/mv/run/build_scene.py      (from the repository root)
"""
import json
from pathlib import Path

root = Path(__file__).resolve().parents[5]
m = json.loads((root / "realms/tracks/003_INFINITE_MIND/mv/songmap.json").read_text())
src = (root / "freq/circuit/realms_003.src.html").read_text()
beats = json.dumps([round(b, 3) for b in m["beats"]])
down = json.dumps([round(b, 3) for b in m["downbeats"]])
out = src.replace("__BEATS__", beats).replace("__DOWNBEATS__", down)
(root / "freq/circuit/realms_003.html").write_text(out)
print(f"freq/circuit/realms_003.html: {len(m['beats'])} beats, {len(m['downbeats'])} downbeats")
