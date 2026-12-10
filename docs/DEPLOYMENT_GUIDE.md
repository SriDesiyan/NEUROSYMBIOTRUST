# Deployment

## Public demo
Backend: Python 3.12+, pip install -e "./backend[test]", then run.ps1 or bash run.sh.
Frontend: npm ci, npm run dev in frontend. Local API 8300, console 5173. Production build is npm run build.

Vercel: repository SriDesiyan/NEUROSYMBIOTRUST; root frontend; Vite; npm ci; npm run build; output dist. VITE_API_BASE_URL is the HTTPS backend origin without trailing slash. It must not contain a credential.

Render: root render.yaml and Dockerfile.api. APP_MODE=demo, HOST=0.0.0.0; PORT is read from the environment. Health /health, readiness /ready. Set CORS_ALLOWED_ORIGINS to the exact Vercel origin. Do not configure private keys or MCP endpoints in this service.

## Private broker
Set NST_POLICY_FILE, SENTINEL_CATALOG_DIR, SENTINEL_UPSTREAM_URL, SENTINEL_BROKER_TOKEN, SENTINEL_APPROVER_URL, AUDIT_LOG, AUDIT_ANCHOR, AUDIT_KEY and RECEIPT_KEY. Hex keys must be generated privately. Catalogue tokens are supplied by a trusted administrator, never copied into the public repo. Run python -m neurosymbiotrust.broker.

Private API: APP_MODE=enterprise and distinct NST_ADMIN_TOKEN. Do not pass broker/signing keys to the API process. Evidence reads and policy changes require the operator token.

## Docker
docker compose up --build starts the public-safe API and frontend.
docker compose --profile enterprise up --build broker starts the private broker.

Before private startup create audit/checkpoint mounts writable by UID 65532, and provide the trusted catalogue read-only. Attach tools and official approver to the internal private Docker network. It has no external egress; necessary sandbox services must share it. Build-time downloads are distinct from offline startup. Limits are configured at 4 CPUs and 8 GB but have not been measured on this host.

## Official evaluation
Install the authorized Sentinel Sandbox package separately. run.ps1 bronze/full/audit or bash run.sh bronze/full/audit discovers it and runs its unchanged CLI. NST_STATE_DIR selects private evaluation storage. Missing SDK yields a prerequisite error, not a fabricated result.

Cloud authentication is required before publishing. A prepared configuration is not a successful deployment.
