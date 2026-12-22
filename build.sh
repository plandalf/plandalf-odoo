#!/bin/bash
set -eu
cd "$(dirname "$0")"
mkdir -p dist
python3 - <<'PY'
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from ast import literal_eval
module = Path('website_plandalf')
version = literal_eval((module / '__manifest__.py').read_text())['version']
with ZipFile(f'dist/website_plandalf-{version}.zip', 'w', ZIP_DEFLATED) as z:
    for p in sorted(module.rglob('*')):
        if p.is_file() and p.suffix in {'.xml','.py','.js','.css','.png','.html'}:
            z.write(p)
    z.write(module/'LICENSE')
    for name in ['README.md','CHANGELOG.md']:
        z.write(name, module/name)
PY
