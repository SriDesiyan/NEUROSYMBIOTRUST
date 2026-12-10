"""Fail a release if staged content includes credentials, archives or unrelated trees."""

import re
import subprocess
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
paths = (
    subprocess.check_output(["git", "ls-files", "--cached", "-z"], cwd=root)
    .decode()
    .split("\0")
)
patterns = {
    "private key": re.compile(rb"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    "GitHub token": re.compile(
        rb"\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,})\b"
    ),
    "cloud access key": re.compile(rb"\bAKIA[0-9A-Z]{16}\b"),
    "assigned secret": re.compile(
        rb"(?im)^\s*(?:AUDIT_KEY|RECEIPT_KEY|SENTINEL_BROKER_TOKEN|NST_ADMIN_TOKEN)\s*=\s*[\x22\x27]?[A-Za-z0-9_/-]{24,}"
    ),
}
errors = []
for relative in filter(None, paths):
    path = root / relative
    if any(
        part
        in {".deps", ".runtime", ".runtime-user", "runtime", "node_modules", ".venv"}
        for part in path.relative_to(root).parts
    ):
        errors.append(relative + ": forbidden runtime/dependency directory")
    if (
        path.suffix.lower() in {".zip", ".pem", ".key", ".pfx"}
        or path.stat().st_size > 5_000_000
    ):
        errors.append(relative + ": archive, private-key container, or oversized file")
    data = subprocess.check_output(["git", "show", ":" + relative], cwd=root)
    for label, pattern in patterns.items():
        if pattern.search(data):
            errors.append(relative + ": " + label)
print(
    "\n".join(errors)
    if errors
    else f"PASS: {len(list(filter(None, paths)))} staged files; configured secret patterns and release exclusions clean"
)
sys.exit(bool(errors))
