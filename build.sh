#!/bin/sh
set -e
cd "$(dirname "$0")"
python3 build_data.py
python3 - <<'PY'
import json
html = open('index.html').read()
data = open('plan_data.json').read()
i = html.find('const D = ')
j = html.find(';', i)
html = html[:i] + 'const D = ' + data + html[j:]
open('index.html','w').write(html)
PY
python3 render.py
