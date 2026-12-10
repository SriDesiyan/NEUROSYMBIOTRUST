# Reference implementation review

Paths below are relative to each unpacked project root. Reference-only means no source copied or adapted.

| Repository | Implementation examined | Decision |
|---|---|---|
| ChainBreak | backend/engine/invariants.py evaluates chain-state authorization transitions | Reference only; use original bounded run flags instead. |
| HIVE | services/core/src/hive_core/graph/projection.py | Reference only. Viewer projects executed agent-tool pairs, not a HIVE graph. |
| Invock | src/core/policy.ts parses, validates and compiles invocation policies | Reference only; no Invock signatures claimed. |
| Prompt Shield | src/prompt_shield/canary/leak_detector.py defines its canary detector | Reference only; no canary corpus, model or detectors imported. |
| zerotrust | src/zerotrust/broker.py resolves identity/tool attributes | Competition reference only; trust the official verified ToolCall instead. |
| zt-broker | src/zt_broker/identity/verifier.py and policy/evaluator.py | Competition reference only; no grants or thresholds copied. |
| zerotrust-broker | src/sentinel_sandbox/broker_kit.py and catalog/__init__.py | Use official kit at runtime; derive independent role grants from tools.yaml, resources.yaml and agents.yaml. Do not import mybroker. |

Official source and benchmark are separate from the participant code co-located in the same archive. Attribution decisions are in INTEGRATION_MATRIX.md.
