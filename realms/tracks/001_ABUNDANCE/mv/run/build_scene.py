"""Build freq/circuit/realms_001.html from realms_001.src.html, filling in the measured beats and downbeats.

    python3 -I realms/tracks/001_ABUNDANCE/mv/run/build_scene.py      (from the repository root)
"""
import json
from pathlib import Path

root = Path(__file__).resolve().parents[5]
m = json.loads((root / "realms/tracks/001_ABUNDANCE/mv/songmap.json").read_text())
src = (root / "freq/circuit/realms_001.src.html").read_text()
beats = json.dumps([round(b, 3) for b in m["beats"]])
down = json.dumps([round(b, 3) for b in m["downbeats"]])
out = src.replace("__BEATS__", beats).replace("__DOWNBEATS__", down)
(root / "freq/circuit/realms_001.html").write_text(out)
print(f"freq/circuit/realms_001.html: {len(m['beats'])} beats, {len(m['downbeats'])} downbeats")
