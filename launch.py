"""Portable source-tree launcher; official evaluation is an optional external SDK."""

import os
from pathlib import Path
import runpy
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "backend"))
os.environ.setdefault("NST_ROOT", str(ROOT))
os.environ.setdefault("NST_POLICY_FILE", str(ROOT / "policies/grants.json"))
if sys.argv[1:] and sys.argv[1] in {"bronze", "full", "audit", "sentinel"}:
    runpy.run_path(str(ROOT / "sentinel_adapter/run.py"), run_name="__main__")
else:
    from neurosymbiotrust.cli import main

    main()
