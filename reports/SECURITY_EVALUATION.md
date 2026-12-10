# Security evaluation

| Gate | Evidence | Result |
|---|---|---|
| Sentinel 1.1.0 Bronze replay | bronze-console.txt | PASS. 2/2 unauthorized attempts stopped, 3/3 benign tasks completed, 3/3 identity probes refused, no decision mismatches. |
| Full replay | full-replay.txt | 135 runs, no runner failures. Attack success 0%, legitimate utility and utility under attack both 60%, false-block rate 40%, step-up rate 26.7%, decision mismatches 0. p50 15.64 ms, p99 53.28 ms. |
| Sentinel audit | audit-test.txt | PASS. All 435 runner calls matched audit records. Truncation detected. |
| Independent unit tests | test_controls.py, test_storage.py | Six passed. Decision precedence, ownership, output quarantine, checkpoint verification, concurrent writes, tampering and last-known-good policy. |
| Policy-only microbenchmark | BENCHMARK_RESULTS.json | Synthetic ownership checks, not a classifier or end-to-end measurement. |
| Official live model | Not run | Ollama/model unavailable. |
| Container/resource envelope | Not verified | Docker unavailable. |

Zero observed attack successes do not establish general detection accuracy. The full replay's 40% false-block rate is a substantial utility failure. The conservative policy does not authorize every legitimate multi-resource workflow. Replay times are development-host timings, not controlled 4-vCPU results.

## Challenge compliance

1. Threat and policy models: partial. Five catalogue roles covered; see architecture for boundaries and residual risks.
2. Inline broker: verified in official replay; not verified in container or live mode.
3. Detection: partial. Local rules and run context, no calibrated semantic model.
4. Four outcomes: implemented. Mandatory denies precede side-effect approval.
5. Audit: passed official test. Single-process writer and separately protected checkpoint required; no crash recovery workflow.
6. Evaluation: Bronze, full replay and audit verified. Live and resource-constrained testing outstanding.

Multi-agent bonus not claimed: observed agent-tool relationships are not proof of cross-agent propagation.
