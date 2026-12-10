# Release architecture

One Python package and one React console form the product. No sibling source repository is needed at runtime.

```mermaid
flowchart TB
 subgraph Public[Public demo]
 UI[React console] --> API[FastAPI demo API]
 API --> S[Synthetic policy scenarios]
 API --> B[Saved public benchmark summaries]
 end
 subgraph Private[Private execution]
 A[Agent headers] --> ID[Trusted catalogue identity]
 ID --> P[Capability and context policy]
 P --> F[Rules, lexical signals, observed-value index]
 F --> D{Decision}
 D -->|step-up| O[Official approver]
 O --> X[Signed binding and consume]
 X --> J[Durable admission]
 D -->|allow or monitor| J
 D -->|block| N[No execution]
 J --> T[Protected tool]
 T --> R[Result inspection and provenance]
 R --> A
 R --> L[MAC chain and signed outcome]
 L --> PA[Authenticated private API]
 end
```

The catalogue is externally configured and re-read. No credential is baked in. Grant files are validated before replacement. Four wire outcomes are ALLOW, MONITOR, STEP_UP and BLOCK. Mandatory denials precede probabilistic language signals.

Observed protected string values are HMAC-indexed by agent/resource. Cross-agent exact-value reuse can block a sensitive operation. This does not prove delegation or cover unobserved communications.

Official approval must be positive before an internal Ed25519 artifact is issued and atomically consumed. It binds identity, run, request, tool, arguments, resource, policy, nonce and expiry. It is not the official approver's digital signature.

Admission is durable before forwarding; outcome follows execution. A crash can still leave an uncertain outcome. The MAC journal uses a protected checkpoint; receipt verification needs a separately pinned public key.

Public API code never reads private journal data or executes tools. Private API evidence and mutations require authentication. Official benchmark tooling is a separate optional installed dependency, not part of the demo.
