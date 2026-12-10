"""Record the installed runtime dependency closure, excluding local tools."""

from importlib.metadata import distribution
from packaging.requirements import Requirement
from pathlib import Path
import json

root = Path(__file__).resolve().parents[1]
queue = ["mcp", "httpx", "PyYAML", "cryptography", "fastapi", "uvicorn"]
seen = {}
while queue:
    name = queue.pop()
    package = distribution(name)
    canonical = package.metadata["Name"]
    if canonical in seen:
        continue
    seen[canonical] = package.version
    for text in package.requires or ():
        dep = Requirement(text)
        if dep.marker is None or any(
            dep.marker.evaluate({"extra": extra}) for extra in ("", "crypto")
        ):
            queue.append(dep.name)
lines = []
for name, version in sorted(seen.items(), key=lambda item: item[0].lower()):
    marker = '; sys_platform == "win32"' if name.lower() == "pywin32" else ""
    lines.append(f"{name}=={version}{marker}")
(root / "backend/requirements-lock.txt").write_text("\n".join(lines) + "\n")
(root / "reports/runtime-dependencies.json").write_text(json.dumps(seen, indent=2))
print(f"Recorded {len(seen)} runtime distributions")
