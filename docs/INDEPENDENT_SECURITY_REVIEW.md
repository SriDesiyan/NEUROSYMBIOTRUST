# Security review (internal, not a third-party audit)

| Severity | Finding | Treatment / evidence |
|---|---|---|
| High | Owner-ID equality denied legitimate security workflows | Explicit bounded department capability; contextual policy tests and full replay |
| High | A transient approval boolean alone did not bind later forwarding to a policy and request | Ed25519 internal binding with expiry and atomic consumption; mutation and replay tests |
| High | Irreversible effect could occur before any durable evidence | Added pre-forward admission; completion can still be lost on storage failure or process crash |
| High | Concurrent same-run requests could race provenance updates | Serialize dispatch by run; compare agent and run in state. Production load and cancellation still need independent stress tests |
| Medium | Shared graph resource exhaustion / unsafe deserialization | Bounded keyed index, bounded YAML events and no aliases; tests exercise expiry and nesting |
| Medium | Graph blind spots, common values and restart | Documented exact-value scope, no claim of complete flow control |
| Medium | Development services share a host user | Console no longer inherits signing keys in its environment; same-user filesystem access remains possible |
| Medium | Policy edit vs in-flight call; audit checkpoint crash window | Single-process policy publication, recheck on approval; neither forms a distributed atomic transaction |
| Medium | Text signals and output quarantine may block benign documents | No independent real-world accuracy claim. Small lexical model does not establish intent. |
| Medium | Timeout can leave upstream execution uncertain | Do not retry writes automatically; reconcile with independent tool evidence. |
