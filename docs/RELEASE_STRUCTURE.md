# Release structure

- backend/neurosymbiotrust: public/private API, MCP transport, contextual policy, detection, flow index, signed approvals and audit.
- backend/tests: independent enforcement, tamper-evidence and public-boundary tests.
- frontend/src: React/TypeScript console and explicitly recorded replay metrics.
- frontend/public: original favicon and local-font declaration.
- policies: role tool grants.
- sentinel_adapter: optional official evaluator integration, no bundled sandbox.
- deployment: frontend image and reverse-proxy configuration.
- scripts: evidence summarization, scoped microbenchmark, runtime locking and release scan.
- docs, reports, submission: implementation evidence, limitations and presentation material.
- .github/workflows: standard CI without private evaluation credentials.

Runtime secrets, dependencies, build output, source archives and all reference trees are excluded.
