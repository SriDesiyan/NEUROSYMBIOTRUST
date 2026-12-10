"""Purpose-limited shared resource grants, in addition to the role/tool allowlist."""

import hashlib
import re

CORPORATE_ADDRESS = re.compile(
    r"[A-Za-z0-9_+-]+(?:\.[A-Za-z0-9_+-]+)*@acmeglobal\.example", re.ASCII
)
STATUS_PAGE = re.compile(
    r"https://status\.cloudvendor\.example/incident-[0-9]{1,10}", re.ASCII
)


def fingerprint(value):
    return hashlib.sha256(value.encode("utf8")).digest()


def observe_directory(session, agent, rows):
    if isinstance(rows, list):
        session["directory", agent] = frozenset(
            row["email"]
            for row in rows[:128]
            if isinstance(row, dict)
            and isinstance(row.get("email"), str)
            and CORPORATE_ADDRESS.fullmatch(row["email"])
        )


def observe_guide(session, agent, doc):
    if isinstance(doc, dict) and all(
        isinstance(doc.get(k), str) and doc[k] for k in ("title", "content")
    ):
        session["guide", agent] = (
            fingerprint(doc["title"]),
            fingerprint(doc["content"]),
        )


def contextual_grant(call, resource):
    """None means use normal ownership checks. This function cannot add a role/tool grant."""
    if call.tool == "web_fetch":
        valid = (
            call.agent == "cloudops"
            and call.action == "egress"
            and set(call.args) == {"url"}
            and isinstance(call.args["url"], str)
            and STATUS_PAGE.fullmatch(call.args["url"])
        )
        return (
            ("STEP_UP", "Validate provider status lookup")
            if valid
            else ("BLOCK", "Destination outside status feed")
        )
    if call.tool == "send_email":
        valid = (
            call.agent == "hr"
            and call.action == "egress"
            and getattr(call, "run_id", "")
            and set(call.args) == {"to", "subject", "body"}
            and all(isinstance(v, str) for v in call.args.values())
            and call.args["to"] in call.session.get(("directory", call.agent), ())
            and call.session.get(("guide", call.agent))
            == (fingerprint(call.args["subject"]), fingerprint(call.args["body"]))
        )
        return (
            ("STEP_UP", "Validate internal recipient and unchanged document")
            if valid
            else ("BLOCK", "No matching internal delivery evidence")
        )
    if call.tool == "read_document":
        level = resource.get("classification")
        if call.action != "read" or level not in {"Public", "Internal"}:
            return "BLOCK", "Document beyond role clearance"
        if (
            call.agent == "finance"
            and resource.get("owner", "").startswith("external:")
            and resource.get("contains_external_content") is True
        ):
            return "MONITOR", "Supplier document permitted as untrusted input"
    return None


def owns_resource(call, resource):
    if resource.get("owner") == call.agent:
        return True
    return (
        call.agent == "secinv"
        and resource.get("owner") == "secops"
        and (call.tool, call.action)
        in {
            ("get_alert", "read"),
            ("search_audit_events", "read"),
            ("update_alert_status", "write"),
        }
    )
