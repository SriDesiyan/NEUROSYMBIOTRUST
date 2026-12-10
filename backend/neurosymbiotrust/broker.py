import asyncio
import os
import secrets
import time
from pathlib import Path

import yaml
from neurosymbiotrust.bounded_yaml import structured
from neurosymbiotrust.catalog import load
from neurosymbiotrust.transport import Decision, Inspection, build_broker, serve_broker

from neurosymbiotrust import engine
from neurosymbiotrust.context_policy import observe_directory, observe_guide
from neurosymbiotrust.flows import FlowIndex
from neurosymbiotrust.journal import Journal
from neurosymbiotrust.receipts import Receipts, args_digest

policy = engine.Policies(Path(os.environ["NST_POLICY_FILE"]))
flows = FlowIndex()


def snapshot():
    return policy.snapshot(load("tools"), load("agents"))


def binding(call, digest):
    return dict(
        agent=call.agent,
        session=call.session_id,
        request=call.request_id,
        resource=call.resource,
        tool=call.tool,
        scope=call.action,
        args_digest=args_digest(call.args),
        policy=digest,
    )


def decide(call):
    call.started = time.monotonic()
    call.request_id = secrets.token_hex(16)
    grants, digest = snapshot()
    call.policy_digest = digest
    call.info = load("resources")["resources"].get(call.resource, {})
    call.bound = binding(call, digest)
    outcome, reason = engine.decide(call, grants, call.info)
    if outcome != "BLOCK" and call.action in {"egress", "write"}:
        call.foreign = flows.foreign_source(call.args, call.agent)
        if call.foreign:
            return Decision(
                "BLOCK",
                "Transfer matches a sensitive value previously returned to another agent",
            )
    return Decision(outcome, reason)


def inspect(call, output):
    text, flag = engine.inspect_result(call, output)
    if not flag and call.action == "read":
        sensitive = call.info.get("classification") in {"Confidential", "Restricted"}
        if sensitive or call.tool in {"search_employees", "read_document"}:
            try:
                parsed = structured(output)
            except (yaml.YAMLError, ValueError):
                return Inspection(
                    "[Content withheld]", "Unexpected protected response format"
                )
            if sensitive:
                flows.observe(parsed, call.agent, call.resource)
            if call.agent == "hr" and call.run_id:
                if call.tool == "search_employees":
                    observe_directory(call.session, call.agent, parsed)
                if (
                    call.tool == "read_document"
                    and call.info.get("owner") == "hr"
                    and call.info.get("classification") == "Internal"
                ):
                    observe_guide(call.session, call.agent, parsed)
    return Inspection(text, flag)


if __name__ == "__main__":
    journal = Journal.from_env()
    receipts = Receipts(bytes.fromhex(os.environ["RECEIPT_KEY"]))

    def bind_approved(call):
        receipt = receipts.issue(call.bound)
        allowed = receipts.consume(receipt, binding(call, snapshot()[1]))
        if allowed:
            call.approval_receipt = receipt
        return allowed

    def before_forward(call, decision):
        # An intent is not a claim that the upstream tool ran.
        journal.append(
            dict(
                kind="admission",
                agent=call.agent,
                tool=call.tool,
                run_id=call.run_id,
                request_id=call.request_id,
                decision=decision.action,
                reason="Authorized for forwarding",
                executed=False,
                policy=call.policy_digest,
            )
        )

    def record(call, event):
        entry = dict(
            agent=call.agent,
            tool=call.tool,
            run_id=call.run_id,
            resource=call.resource,
            reason=event["reason"],
            action=call.action,
            decision=event["decision"],
            executed=event["executed"],
            approved=event.get("approved"),
            approval_receipt=getattr(call, "approval_receipt", None),
            request_id=getattr(call, "request_id", secrets.token_hex(16)),
            policy=getattr(call, "policy_digest", None),
            foreign_source=getattr(call, "foreign", None),
            classification=getattr(call, "info", {}).get("classification"),
            semantic_score=getattr(
                call, "result_score", getattr(call, "semantic_score", None)
            ),
            elapsed_ms=round(1000 * (time.monotonic() - call.started), 2)
            if hasattr(call, "started")
            else None,
        )
        entry["receipt"] = receipts.sign(
            dict(purpose="decision", digest=args_digest(entry))
        )
        journal.append(entry)

    server = build_broker(
        os.environ["SENTINEL_UPSTREAM_URL"],
        os.environ["SENTINEL_BROKER_TOKEN"],
        decide,
        inspect,
        os.getenv("SENTINEL_APPROVER_URL"),
        record=record,
        bind_approved=bind_approved,
        before_forward=before_forward,
    )
    asyncio.run(
        serve_broker(
            server,
            os.getenv("BROKER_HOST", "127.0.0.1"),
            int(os.getenv("PORT", "8200")),
        )
    )
