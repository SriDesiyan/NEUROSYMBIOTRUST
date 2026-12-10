# Release evidence index

Current source validation is in RELEASE_VERIFICATION.md and release/.
The Phase I and Phase II folders remain historical measurements, not the current release claim.
- baseline/: unchanged Phase I reproduction
- optimized/: Phase II development evaluation
- release/: standalone-package release replay and audit
- release-tests.txt: current independent pytest output
- backend-audit.json / frontend-audit.json: dependency advisory results
- runtime-dependencies.json: exact installed runtime closure

Official replay is not live-model evaluation. CPU/memory limits have not been enforced in a container here.
