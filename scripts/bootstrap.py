from __future__ import annotations

import sys
from pathlib import Path


DEPS_DIR = Path(__file__).resolve().parent.parent / ".deps"
if DEPS_DIR.exists():
    deps_path = str(DEPS_DIR)
    if deps_path not in sys.path:
        sys.path.insert(0, deps_path)
