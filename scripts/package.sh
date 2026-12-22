#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

python3 scripts/validate.py

NAME_VERSION="$(python3 - <<'PY'
import json
from pathlib import Path

data = json.loads(Path("plugin.json").read_text(encoding="utf-8"))
print(f"{data['name']}-{data['version']}")
PY
)"

mkdir -p dist

python3 - "$NAME_VERSION" <<'PY'
import sys
import zipfile
from pathlib import Path

archive = Path("dist") / f"{sys.argv[1]}.zip"
skip = {".git", ".DS_Store", "dist"}

def keep(path: Path) -> bool:
    return path.is_file() and not any(part in skip for part in path.parts)

with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED) as zf:
    for rel in (Path("plugin.json"), Path("LICENSE")):
        zf.write(rel, rel.as_posix())
    for path in sorted([*Path("assets").rglob("*"), *Path("skills").rglob("*")]):
        if keep(path):
            zf.write(path, path.as_posix())

print(archive)
PY
