# Third-party notices

| Component | Use | License |
|---|---|---|
| Sentinel broker kit | Adapted transport.py; upstream reference remains unchanged | MIT; copyright 2026 Zscaler, Inc.; full text in docs/SENTINEL_LICENSE.txt |
| Sentinel / AgentDojo | Optional external official evaluation only | Retained upstream notice in docs/SENTINEL_NOTICE.txt |
| MCP Python SDK | Streamable HTTP client/server | MIT |
| FastAPI, Starlette, Uvicorn | Management and public-demo API | MIT / BSD-3-Clause |
| HTTPX | Trusted approver HTTP client | BSD-3-Clause |
| PyYAML | Bounded structured parsing | MIT |
| cryptography | Ed25519 and standard cryptographic primitives | Apache-2.0 OR BSD-3-Clause |
| React, React DOM, Vite, TypeScript | Console and build tooling | MIT / Apache-2.0 |
| Lucide React | Interface icons | ISC |

No third-party neural model weights are distributed. The lexical classifier and its small
synthetic training corpus are original project code. System fonts are used without downloads.
Reference-only competitor implementations are not incorporated.

Changes to the official transport: per-agent/run session state, serialized dispatch, bounded
upstream waiting, durable pre-forward admission and post-official-approval binding callback.
This is not represented as an original MCP implementation.
