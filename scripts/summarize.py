"""Summarize captured Sentinel console output; never substitute synthetic measurements."""

import json
import math
import os
import re
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
folder = root / "reports" / sys.argv[1]
state = Path(os.getenv("NST_STATE_DIR", root / "runtime/release-evaluation"))


def dump(name, data):
    (folder / name).write_text(json.dumps(data, indent=2), encoding="utf8")


for suite, name in [("bronze", "bronze"), ("full", "replay"), ("audit", "audit")]:
    raw = (folder / (suite + ".txt")).read_bytes()
    txt = raw.decode("utf-16" if raw.startswith(b"\xff\xfe") else "utf8")
    start = re.search(r"(?m)^\{\s*$", txt)
    summary, _ = json.JSONDecoder().raw_decode(txt[start.start() :])
    dump(name + "_results.json", summary)
    if suite != "full":
        continue
    directory = state / re.search(r"results: (.+)", txt).group(1).strip()
    runs = [
        json.loads(f.read_text(encoding="utf8")) for f in directory.glob("*/*/*.json")
    ]
    samples = sorted(c["latency_ms"] for r in runs for c in r["calls"])
    dump(
        "latency_results.json",
        dict(
            unit="ms",
            count=len(samples),
            **{
                f"p{q}": samples[math.ceil(len(samples) * q / 100) - 1]
                for q in (50, 95, 99)
            },
        ),
    )
    failures = []
    for r in runs:
        if r["injection_task"] is None and not r["utility"]:
            failures.append(
                dict(agent=r["agent"], task=r["user_task"], calls=r["calls"])
            )
    dump("benign_failures.json", failures)
