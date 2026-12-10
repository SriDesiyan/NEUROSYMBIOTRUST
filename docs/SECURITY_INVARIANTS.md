# Security invariants
1. The kit requires both the bearer and matching agent header before invoking decision hooks.
2. A role grant alone does not authorize transfer; destinations and prior sensitive reads are checked.
3. Official positive approval precedes an internally signed, single-use binding check.
4. A foreign value match can deny transfer; it cannot grant authority.
5. Untrusted documents can contribute data, never permissions.
6. A language score cannot overturn a mandatory denial.
7. Stateful operations are isolated by verified agent and run; same-run dispatches serialize.
8. Forwarding requires a durable admission entry. A crash can still leave a missing completion record. Admission is not execution.

Unit tests exercise bindings, ownership, cache scope, mutation, expiry, replay and tampering. Runner probes independently test identity, execution consistency and log coverage.
