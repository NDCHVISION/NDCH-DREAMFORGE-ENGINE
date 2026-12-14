"""Build freq/circuit/realms_002.html from realms_002.src.html (the photoreal 002, hand-maintained source).

    python3 -I realms/tracks/002_SOVEREIGN/mv/run/build_scene.py      (from the repository root)

History: the first 002 rebuild (Dec 13) was generated from the cel-shaded 002B by from_002B.py; that output became
realms_002.src.html, which was then converted to the photoreal engine of 001 and 003 (owner, Dec 13). from_002B.py
is kept for the record and is no longer run.
"""
from pathlib import Path

root = Path(__file__).resolve().parents[5]
src = (root / "freq/circuit/realms_002.src.html").read_text()
(root / "freq/circuit/realms_002.html").write_text(src)
print("freq/circuit/realms_002.html built from realms_002.src.html")
