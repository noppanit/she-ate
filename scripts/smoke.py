#!/usr/bin/env python3
"""Install the plugin with the real Codex CLI and check that every skill loads.

Covers both ways users get the plugin: the release ZIP and the repo marketplace.
Runs in a throwaway CODEX_HOME and needs no OpenAI login.

Usage: smoke.py [path/to/plugin.zip]
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

from validate import REQUIRED_SKILLS, ROOT

MARKETPLACE = Path(".agents/plugins/marketplace.json")


def run(codex: str, env: dict[str, str], *args: str) -> str:
    result = subprocess.run(
        [codex, *args], env=env, capture_output=True, text=True, timeout=120
    )
    if result.returncode != 0:
        sys.exit(f"codex {' '.join(args)} failed:\n{result.stdout}{result.stderr}")
    return result.stdout


def check_install(codex: str, source: Path, home: Path, label: str) -> None:
    home.mkdir()
    env = {**os.environ, "CODEX_HOME": str(home)}
    run(codex, env, "plugin", "marketplace", "add", str(source))
    run(codex, env, "plugin", "add", "she-ate@she-ate")
    # The model-visible prompt lists a skill only if Codex parsed and enabled it.
    prompt = run(codex, env, "debug", "prompt-input", "hello")
    missing = [n for n in REQUIRED_SKILLS if f"she-ate:{n}" not in prompt]
    if missing:
        sys.exit(f"{label}: skills not loaded: {', '.join(missing)}")
    print(f"OK: {label}: {len(REQUIRED_SKILLS)} skills loaded")


def main() -> int:
    codex = shutil.which(os.environ.get("CODEX_BIN", "codex"))
    if codex is None:
        sys.exit("codex not found: npm install -g @openai/codex, or set CODEX_BIN")
    codex = str(Path(codex).absolute())

    version = json.loads((ROOT / "plugin.json").read_text(encoding="utf-8"))["version"]
    default_zip = ROOT / "dist" / f"she-ate-{version}.zip"
    archive = Path(sys.argv[1]) if len(sys.argv) > 1 else default_zip
    if not archive.is_file():
        sys.exit(f"{archive} not found: run ./scripts/package.sh first")

    with tempfile.TemporaryDirectory() as tmp_name:
        tmp = Path(tmp_name)
        unpacked = tmp / "zip"
        with zipfile.ZipFile(archive) as zf:
            zf.extractall(unpacked)
        # The ZIP carries no marketplace file, so add the repo's to install it.
        (unpacked / MARKETPLACE.parent).mkdir(parents=True)
        shutil.copy(ROOT / MARKETPLACE, unpacked / MARKETPLACE)
        check_install(codex, unpacked, tmp / "home-zip", "release ZIP")
        check_install(codex, ROOT, tmp / "home-repo", "repo marketplace")
    return 0


if __name__ == "__main__":
    sys.exit(main())
