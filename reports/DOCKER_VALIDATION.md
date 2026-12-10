# Container validation

GitHub Actions run 48460300948 on commit 49e731754ffe85b2749e407e432b6c45b4bd7985 passed:
- docker compose config --quiet
- docker compose build api frontend
- docker build -f Dockerfile.broker -t neurosymbiotrust-broker:ci .

Evidence: https://github.com/SriDesiyan/NEUROSYMBIOTRUST/actions/runs/48460300948

This verifies Linux image builds. It does not establish a resource-constrained offline official
broker evaluation. A demo startup smoke check is included in the subsequent CI revision.
The local workstation has no Docker daemon. No image size, peak RSS or CPU measurements are claimed.

Run 48460671642 also passed container startup, readiness, frontend API proxy, synthetic simulation and public policy-write rejection.
Evidence: https://github.com/SriDesiyan/NEUROSYMBIOTRUST/actions/runs/48460671642
