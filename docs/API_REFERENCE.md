# API reference
- GET /health: service name, status and mode.
- GET /ready: policy-load readiness.
- GET /snapshot: public mode returns only grant names and recorded metrics; private mode requires an operator token and returns sanitized recent metadata.
- GET /simulation: five synthetic policy calculations, zero upstream calls; private mode authenticated.
- POST /policy: public mode always 403; private mode requires bearer NST_ADMIN_TOKEN, If-Match digest and bounded validated JSON/YAML.
- /mcp: separate private broker endpoint, never exposed by the demo API.

Explicit CORS origins, 16-KiB request-body limit, bounded per-client 120/minute rate limiter.
No stack traces or credentials in error responses. Proxy-forwarded addresses need trusted deployment configuration.
