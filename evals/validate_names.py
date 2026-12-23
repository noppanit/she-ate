import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from validate import REQUIRED_SKILLS as SKILLS  # noqa: E402,F401
