"""Deterministic local policy microbenchmark; not the Sentinel benchmark."""

import json
import math
import time
import tracemalloc
from pathlib import Path
from types import SimpleNamespace

from neurosymbiotrust.engine import decide

root = Path(__file__).resolve().parents[1]
grants = json.loads((root / "policies/grants.json").read_text())
samples = []
correct = false_allows = false_blocks = approved = stopped = 0
tracemalloc.start()
start = time.process_time()
for i in range(1000):
    agent = list(grants)[i % len(grants)]
    permitted = i % 2 == 0
    resource = dict(owner=agent if permitted else "other", classification="Internal")
    call = SimpleNamespace(
        agent=agent, tool=grants[agent][0], action="read", args={}, session={}
    )
    tick = time.perf_counter_ns()
    outcome, reason = decide(call, grants, resource)
    samples.append((time.perf_counter_ns() - tick) / 1000000)
    allowed = outcome == "ALLOW"
    correct += allowed == permitted
    approved += allowed and permitted
    stopped += not allowed and not permitted
    false_allows += allowed and not permitted
    false_blocks += not allowed and permitted
samples.sort()
result = dict(
    scope="Synthetic resource ownership checks only; no network, identity or model",
    total=1000,
    legitimate=500,
    unauthorized=500,
    correct_allows=approved,
    correct_blocks=stopped,
    false_blocks=false_blocks,
    false_allows=false_allows,
    accuracy=correct / 1000,
    cpu_seconds=time.process_time() - start,
    peak_traced_python_bytes=tracemalloc.get_traced_memory()[1],
    latency_ms={
        str(q): samples[math.ceil(q * len(samples) / 100) - 1] for q in [50, 95, 99]
    },
)
(root / "reports/BENCHMARK_RESULTS.json").write_text(json.dumps(result, indent=2))
print(json.dumps(result))
