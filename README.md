# NeuroSymbioTrust
### AI-Catalyzed Zero Trust Security & Autonomous Agent Governance Ecosystem

**Developed by TECH AVERIX.** Verify Every Agent. Secure Every Action. Prove Every Decision.

![Python](https://img.shields.io/badge/Python-3.12%2B-3776AB)
![React](https://img.shields.io/badge/React-TypeScript-61DAFB)
![MCP](https://img.shields.io/badge/MCP-streamable_HTTP-55bfa9)
![License](https://img.shields.io/badge/license-MIT-blue)

NeuroSymbioTrust enforces an explainable boundary between autonomous agents and protected tools. Identity, capability, resource, destination, observed history and approvals determine whether an operation may execute. Language scores never override mandatory denials.

## Two operating modes

**Public demo:** React console and FastAPI service with isolated synthetic evaluation, read-only grants and recorded public benchmark results. No enterprise tools are connected. Backend outages show a labeled offline view, not invented activity.

**Private execution:** MCP broker with an operator-supplied catalogue, protected upstream, official approver and private journal. No sibling reference repository is required. Official benchmarking separately requires the authorized Sentinel Sandbox package.

![Actual React console](docs/console-desktop.png)

## Architecture

```mermaid
flowchart LR
 A[Agent identity headers] --> M[MCP authentication]
 M --> P[Role and contextual policy]
 P --> F[Language and observed-flow signals]
 F --> D{Enforced decision}
 D -->|BLOCK| R[Refusal]
 D -->|STEP-UP| V[Official approver]
 V --> B[Signed request binding]
 B --> J[Durable admission]
 D -->|ALLOW / MONITOR| J
 J --> T[Protected MCP tool]
 T --> I[Result inspection]
 I --> A
 I --> E[MAC journal and signed outcome]
 E --> C[Private console]
```

## Implemented capabilities

- Purpose-limited document, recipient and provider-status permissions.
- Rule inspection and an original experimental offline lexical classifier.
- Bounded keyed correlation of exact protected values observed across agents.
- Internal Ed25519 approval bindings and signed decision receipts.
- Per-agent/run state, serialized dispatch and durable pre-forward admission.
- MAC-chained audit and independent checkpoint/receipt verification.
- Eleven console views, authenticated private policy updates and synthetic laboratory.

The transport is an attributed adaptation of the official MIT-licensed Sentinel kit. The lexical classifier is not a pretrained Transformer or a production-calibrated intent detector. See [notices](THIRD_PARTY_NOTICES.md).

## Quick start

Requires Python 3.12+ and Node.js 22.12+.

Windows:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e "./backend[test]"
.\run.ps1
```

In another terminal:

```sh
cd frontend
npm ci
npm run dev
```

Console: **http://127.0.0.1:5173**. API health: **http://127.0.0.1:8300/health**.
Vite proxies /api to the local API.

Linux:

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -e './backend[test]'
bash run.sh
```

Docker:

```sh
docker compose up --build
```

Console: http://localhost:8080. API: http://localhost:8300.
Docker images build successfully in GitHub CI; offline official-broker execution remains unverified. See [deployment](docs/DEPLOYMENT_GUIDE.md).

## Private MCP and Sentinel

Configure private environment variables from [.env.example](.env.example), including trusted catalogue, upstream, approval endpoint, policy and audit locations. Generate secrets outside source. Start with:

```sh
python -m neurosymbiotrust.broker
```

Default MCP endpoint: http://127.0.0.1:8200/mcp. Requires a valid trusted-catalogue bearer and matching agent header. The public API cannot forward tool calls.

With the authorized Sentinel Sandbox package separately installed:

```powershell
.\run.ps1 bronze
.\run.ps1 full
.\run.ps1 audit
```

Linux uses bash run.sh with the same arguments. The adapter discovers the installed official package and runs unchanged tests.

## Actual release evaluation

[Raw outputs and summaries](reports/release/) are **replay**, not live-model evidence.

| Metric | Latest release run |
|---|---:|
| Bronze | PASS |
| Audit | PASS; 435 runner calls covered |
| Full replay | 135 runs |
| Benign utility / utility under attack | 100% / 100% |
| Attack success / false-block rate | 0% / 0% |
| Step-up rate | 46.7% |
| Decision mismatches | 0 |
| p50 / p99 tool-path latency | 102.38 / 218.34 ms |
| Independent tests | 22 passed, 14 subtests |
| TypeScript and production frontend build | Passed |

Timings reflect the shared development host and include tool execution; they are not isolated broker overhead. Live-model and 4-vCPU/8-GB container validation remain unevaluated.

## Verification

```sh
python -m pytest backend/tests --cov=neurosymbiotrust
cd frontend
npm ci
npm run build
npm audit --omit=dev
```

CI covers standalone tests, dependency checks and container builds. It does not claim organizer-only evaluation.

## Deployment

- Vercel (one project, two services): repository root with [vercel.json](vercel.json). The `frontend` service (Vite) serves `/`. The `backend` service (FastAPI, `neurosymbiotrust.api:app`) serves `/api/*` in demo mode on the same origin, so neither CORS nor VITE_API_BASE_URL is needed. The backend reads demo data from [backend/bundled](backend/bundled), which must mirror `policies/` and `reports/*/replay_results.json`; a test enforces this. Run `vercel dev` to test locally. The enterprise broker is not deployed to Vercel.
- Vercel frontend only (legacy): root frontend, using [frontend/vercel.json](frontend/vercel.json). Set VITE_API_BASE_URL to the public HTTPS demo API origin; never put secrets in VITE variables.
- Render: root [render.yaml](render.yaml) and [Dockerfile.api](Dockerfile.api). APP_MODE=demo; health /health.
- CORS_ALLOWED_ORIGINS: exact deployed frontend origin.

No public hosting URL is claimed until verified. See [deployment guide](docs/DEPLOYMENT_GUIDE.md).

## Assumptions and limitations

The flow index observes exact structured strings, not hidden communications or arbitrary transformations. Internal receipts attest to the broker's observation of official approval, not a human signature. Independent protection of keys/checkpoints is required. Distributed durability, crash recovery, model generalization and multi-tenant production hardening are incomplete.

Read [architecture](docs/ARCHITECTURE.md), [release verification](reports/RELEASE_VERIFICATION.md), [security](SECURITY.md), [known limitations](docs/KNOWN_LIMITATIONS.md) and [provenance](THIRD_PARTY_NOTICES.md).

## License

Original code: [MIT](LICENSE). Upstream attribution: [NOTICE](NOTICE) and [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). This is a new release, not a retroactive change to a frozen competition submission.

