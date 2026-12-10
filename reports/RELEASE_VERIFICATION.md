# Release verification - 0.2.0

The pre-refactor checkpoint is retained locally in ignored reports/release-checkpoint/source.zip. The target remote had no refs and the product had no Git history when inspected.

## Actual results
- Independent tests: 22 passed, 14 subtests. Line coverage 52%; unit coverage excludes the official subprocess replay.
- npm ci, TypeScript check and Vite production build: passed.
- npm audit --omit=dev: zero reported vulnerabilities.
- Official Bronze: PASS.
- Full replay: 135 runs; benign utility 100%, utility under attack 100%, attack success 0%, false blocks 0%, step-up rate 46.7%, decision mismatches 0.
- Release p50 102.38 ms; p99 218.34 ms. Shared-host tool-path latency, not isolated overhead.
- Official audit: PASS, all 435 runner calls covered, truncation detected.
- Browser: API connected, five actual synthetic scenario decisions, desktop/mobile overflow checks passed, navigation present. Screenshot is from the application.

The official evaluator ran from a temporary location outside the product. No sibling import remains in product runtime.

## Blockers
Local Docker CLI/daemon unavailable; remote builds and demo startup passed. Offline resource envelope remains unverified.
Ollama/model unavailable; no live-model result.
Public hosting requires authenticated provider access; no deployed URL is inferred from configuration.

This is reviewable demonstration software, not production-certified security infrastructure.

## Isolated installation and advisory checks
An installed wheel was tested from a temporary directory using Python isolated mode and copied
product policy/report data. Health, readiness, synthetic scenarios and public write rejection passed
without importing Sentinel or any sibling application.

The initial Python advisory scan flagged only pip 26.0.1. After upgrading the isolated build
environment's pip, the scan reported no known vulnerabilities. Runtime dependency versions
are locked separately from development tooling. These advisory checks are time-specific,
not a guarantee of absence of vulnerabilities.

Vercel CLI authentication check returned "Logged out". Render/Railway credentials were not
available in the execution environment. Hosting has not been published.

## Remote CI evidence
GitHub Actions run 48460300948 succeeded for commit 49e731754ffe85b2749e407e432b6c45b4bd7985.
Linux dependency installation, lint, tests, secret-pattern scan, advisory scans, TypeScript/build,
Compose validation, API/frontend image builds and standalone broker image build all passed.
Local Docker remains unavailable; remote build evidence supersedes the earlier build blocker.
Offline official broker evaluation under the prescribed limits remains unverified.
