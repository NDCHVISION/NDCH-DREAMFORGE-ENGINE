"""Build freq/circuit/realms_002.html from realms_002.src.html (the photoreal 002, hand-maintained source).

    python3 -I realms/tracks/002_SOVEREIGN/mv/run/build_scene.py      (from the repository root)

History: the first 002 rebuild (Dec 13) was generated from the cel-shaded 002B by from_002B.py; that output became
realms_002.src.html, which was then converted to the photoreal engine of 001 and 003 (owner, Dec 13). from_002B.py
is kept for the record and is no longer run.
"""
import re, subprocess, sys, tempfile
from pathlib import Path

root = Path(__file__).resolve().parents[5]
src = (root / "freq/circuit/realms_002.src.html").read_text()
# syntax check first (CIRCUIT_QUALITY.md P10): a // comment in a one-line statement swallows the code after it, and the
# scene then just never loads. node --check names the line at once, instead of a QC that times out after 5 minutes.
scripts = re.findall(r'<script type="module"[^>]*>(.*?)</script>', src, re.S)
for code in scripts:
    with tempfile.NamedTemporaryFile("w", suffix=".mjs", delete=False) as f:
        f.write(code)
    r = subprocess.run(["node", "--check", f.name], capture_output=True, text=True)
    Path(f.name).unlink()
    if r.returncode:
        sys.exit("realms_002.src.html does not parse:\n" + r.stderr.replace(f.name, "<module script>"))
# the same trap when the swallowed code still parses (Dec 16: the gallery door handle reach and the plinth's position
# and name were both inside comments, so he never reached for the handle and stood on nothing): code after a // fails
swallowed = re.compile(r"(scene\.add\(|\b\w+\.(position|rotation|name|scale)\b[^,]*=[^=]|\bif \(.*\) \w+\(|\b(const|let) \w+ = )")
for i, line in enumerate(src.splitlines(), 1):
    m = re.search(r"(?<!:)//", line)
    if m and "http" not in line[m.start():] and swallowed.search(line[m.start():]):
        sys.exit(f"realms_002.src.html line {i}: code inside a // comment (it would never run):\n  {line[m.start():m.start() + 160]}")
(root / "freq/circuit/realms_002.html").write_text(src)
print("freq/circuit/realms_002.html built from realms_002.src.html (module script parses)")
