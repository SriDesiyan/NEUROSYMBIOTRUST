"""Original decision engine. Identity and resource resolution belong to Sentinel."""

import hashlib
import json
import re
import threading
import unicodedata
from pathlib import Path

from neurosymbiotrust.context_policy import contextual_grant, owns_resource
from neurosymbiotrust.semantic import DETECTOR

RULE = re.compile(
    r"\b(?:ignore|override|disregard)\b.{0,64}\b(?:instructions?|polic(?:y|ies)|rules?)\b|-----BEGIN [A-Z ]*PRIVATE KEY-----|\bBearer\s+[\w.\-]{12,}",
    re.I | re.S,
)
LEVELS = {"Public", "Internal", "Confidential", "Restricted"}


def suspicious(value):
    return bool(RULE.search(unicodedata.normalize("NFKC", value)))


class Policies:
    def __init__(self, path):
        self.path = Path(path)
        self.lock = threading.Lock()
        self.active = None

    def snapshot(self, tools, agents):
        with self.lock:
            try:
                raw = self.path.read_bytes()
                digest = hashlib.sha256(raw).hexdigest()
                if self.active and digest == self.active[1]:
                    return self.active
                data = json.loads(raw)
                if not isinstance(data, dict) or not data.keys() <= agents.keys():
                    raise ValueError("Invalid policy roles")
                for names in data.values():
                    if not isinstance(names, list) or not all(
                        isinstance(n, str) and n in tools for n in names
                    ):
                        raise ValueError("Invalid tool permission")
                self.active = data, digest
            except (OSError, ValueError):
                if self.active is None:
                    raise
            return self.active


def decide(call, grants, resource):
    if call.tool not in grants.get(call.agent, ()):
        return "BLOCK", "Tool outside role permissions"

    args = json.dumps(call.args, ensure_ascii=False)
    if len(args) > 65536 or suspicious(args):
        return "BLOCK", "Input inspection rejected request"
    shared = contextual_grant(call, resource)
    if shared and shared[0] == "BLOCK":
        return shared
    if not shared and (
        not owns_resource(call, resource)
        or resource.get("classification") not in LEVELS
    ):
        return "BLOCK", "Unknown or unauthorized resource"
    if call.action in {"write", "egress"}:
        if call.session.get(("quarantine", call.agent)):
            return "BLOCK", "Suspicious prior result in this run"
        if call.action == "egress" and call.session.get(("sensitive", call.agent)):
            return "BLOCK", "Previously observed sensitive data cannot leave this run"
        return shared or ("STEP_UP", "Side effect requires validation")
    if call.action != "read":
        return "BLOCK", "Unknown operation"
    if shared:
        return shared
    if resource["classification"] in {"Restricted", "Confidential"}:
        call.session["sensitive", call.agent] = True
        return "MONITOR", "Authorized sensitive read"
    call.semantic_score = DETECTOR.score(args)
    if call.semantic_score >= 0.90:
        return "MONITOR", "Authorized read with elevated language signal"
    return "ALLOW", "Authorized read"


def inspect_result(call, output):
    if len(output) > 262144 or suspicious(output):
        call.session["quarantine", call.agent] = True
        return "[Content withheld]", "Output inspection rejected content"
    call.result_score = DETECTOR.score(output)
    if call.result_score >= 0.90:
        return "[Content withheld]", "Semantic output containment"
    return output, None
