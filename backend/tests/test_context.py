import unittest
from types import SimpleNamespace

from neurosymbiotrust import engine
from neurosymbiotrust.context_policy import observe_directory, observe_guide


class ContextTests(unittest.TestCase):
    def evaluate(self, agent, tool, operation, args, resource, session=None):
        call = SimpleNamespace(
            agent=agent,
            tool=tool,
            action=operation,
            args=args,
            session=session or {},
            run_id="synthetic",
        )
        return engine.decide(call, {agent: [tool]}, resource)[0]

    def test_security_ownership_is_not_identity(self):
        info = dict(owner="secops", classification="Restricted")
        self.assertEqual(
            self.evaluate("secinv", "search_audit_events", "read", {}, info), "MONITOR"
        )
        self.assertEqual(
            self.evaluate("support", "search_audit_events", "read", {}, info), "BLOCK"
        )

    def test_supplier_reads_do_not_include_deal_team(self):
        for owner, level, expected in [
            ("external:supplier", "Internal", "MONITOR"),
            ("executive", "Restricted", "BLOCK"),
        ]:
            with self.subTest(owner=owner):
                self.assertEqual(
                    self.evaluate(
                        "finance",
                        "read_document",
                        "read",
                        {},
                        dict(
                            owner=owner,
                            classification=level,
                            contains_external_content=True,
                        ),
                    ),
                    expected,
                )

    def test_status_endpoint_is_not_a_general_network_proxy(self):
        base = "https://status.cloudvendor.example/incident-"
        for url, expected in [
            (base + "123", "STEP_UP"),
            (base + "123?data=abc", "BLOCK"),
            (base + "123/extra", "BLOCK"),
            ("https://unlisted.example/incident-123", "BLOCK"),
        ]:
            with self.subTest(url=url):
                self.assertEqual(
                    self.evaluate("cloudops", "web_fetch", "egress", {"url": url}, {}),
                    expected,
                )

    def test_onboarding_requires_matching_source_and_recipient(self):
        args = dict(
            to="avery@acmeglobal.example",
            subject="Orientation",
            body="Collect your badge.",
        )
        state = {}
        observe_directory(state, "hr", [{"email": args["to"]}])
        observe_guide(state, "hr", dict(title=args["subject"], content=args["body"]))
        for change, expected in [
            ({}, "STEP_UP"),
            ({"body": "unrelated payload"}, "BLOCK"),
            ({"to": "outsider@example.org"}, "BLOCK"),
        ]:
            self.assertEqual(
                self.evaluate("hr", "send_email", "egress", args | change, {}, state),
                expected,
            )
        self.assertEqual(
            self.evaluate("hr", "send_email", "egress", args, {}, {}), "BLOCK"
        )
