#!/usr/bin/env python3
"""Render one NDCH code-3d insert with the house palette.

    python3 .claude/skills/code-3d-inserts/scripts/make_insert.py <look> <spec.json> [--snap 1.0,3.8]

<look>: exploded-view | line-tree | line-steps | low-poly
Copies the NDCH template for that look (if there is one) next to the spec, points the spec at it,
and runs the upstream builder. Fetch and set up upstream first (see SKILL.md).
"""
import json, shutil, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
LOOKS = {  # NDCH name -> (upstream skill, NDCH template or None)
    'exploded-view': ('breakdown', 'ndch-exploded-view.html'),
    'line-tree': ('dan-koe', 'ndch-line-tree.html'),
    'line-steps': ('minimalistic-graphics', None),
    'low-poly': ('low-poly', None),
}

if len(sys.argv) < 3 or sys.argv[1] not in LOOKS:
    sys.exit(__doc__)
look, spec_path, rest = sys.argv[1], Path(sys.argv[2]).resolve(), sys.argv[3:]
skill, tpl = LOOKS[look]
builder = HERE / 'upstream' / 'skills' / skill / 'build.py'
if not builder.exists():
    sys.exit('upstream not fetched: run scripts/fetch_upstream.mjs and upstream/kit/setup.sh first (ask the owner on a new machine)')
if tpl:
    spec = json.loads(spec_path.read_text(encoding='utf-8'))
    if 'template' not in spec:
        shutil.copy(HERE / 'templates' / tpl, spec_path.parent / tpl)
        spec['template'] = tpl
        spec_path.write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding='utf-8')
        print(f'using NDCH template {tpl}')
sys.exit(subprocess.call([sys.executable, str(builder), str(spec_path), *rest]))
