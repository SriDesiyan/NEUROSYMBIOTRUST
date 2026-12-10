# Integration and licensing decisions

| Reference | License found | Integration |
|---|---|---|
| ChainBreak | No root license found | Reference only; no invariant implementation imported. |
| HIVE | MIT | Reference only; no graph service imported. |
| Invock | Apache-2.0 | Reference only; no identity or approval implementation imported. |
| Prompt Shield | Apache-2.0 | Reference only; no detector weights or code imported. |
| zerotrust | MIT | Reference only; no participant policy or audit code used. |
| zt-broker | Apache-2.0 | Reference only; no participant frontend or detectors used. |
| zerotrust-broker | MIT, Zscaler | Runtime dependency on sentinel_sandbox/broker_kit.py (streamable HTTP, identity, upstream forwarding and approver) and sentinel_sandbox/catalog/__init__.py (reloadable resource catalogue). No changes to either. Participant mybroker/ is not used. |

Exact reference paths are in SOURCE_INVENTORY.md. Policy decisions, result inspection, checkpointed journal and event viewer are new implementations. The kit swallows record-hook exceptions after execution: it does not guarantee all completed side effects have durable evidence. Its approval service returns a boolean; that is not a signed approval receipt. Do not distribute the local dependency cache as an independently cleared release.

## Standalone release correction
The product now contains backend/neurosymbiotrust/transport.py, adapted from the official MIT
broker kit with retained Zscaler notices. Catalogue loading is an original configurable module.
No runtime import references the sibling source trees. Official evaluation is an optional
separately installed SDK; the seven application directories are neither vendored nor submodules.
