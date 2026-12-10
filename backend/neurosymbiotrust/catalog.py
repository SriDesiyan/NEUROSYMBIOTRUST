"""Original reloadable trusted catalogue loader. No baked-in identities or credentials."""

import os
import threading
from pathlib import Path

from neurosymbiotrust.bounded_yaml import structured

_lock = threading.Lock()


def load(name):
    if name not in {"agents", "tools", "resources"}:
        raise ValueError("Unknown catalogue")
    directory = os.environ.get("SENTINEL_CATALOG_DIR")
    if not directory:
        raise RuntimeError("SENTINEL_CATALOG_DIR must identify a trusted catalogue")
    with _lock:
        path = Path(directory) / (name + ".yaml")
        if path.stat().st_size > 1048576:
            raise ValueError("Catalogue exceeds size limit")
        data = structured(path.read_text(encoding="utf8"))
        if not isinstance(data, dict):
            raise ValueError("Catalogue must be a mapping")
        return data
