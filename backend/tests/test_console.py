import os
import hashlib
import json
import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient
from neurosymbiotrust import api
from neurosymbiotrust.bounded_yaml import structured


class Management(unittest.TestCase):
    def setUp(self):
        api.rate.clear()
        self.client = TestClient(api.app)

    def test_reject_aliases_and_depth(self):
        for value in ["x: &item [1]\ny: *item", "[" * 30 + "1" + "]" * 30]:
            with self.assertRaises(ValueError):
                structured(value)

    def test_demo_never_reads_enterprise_journal(self):
        with patch.dict(
            os.environ,
            {"AUDIT_LOG": "nonexistent-secret-file", "NST_ADMIN_TOKEN": "test-only"},
        ):
            response = self.client.get("/snapshot")
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.json()["events"], [])
            self.assertNotIn("test-only", response.text)
            self.assertEqual(self.client.post("/policy", json={}).status_code, 403)

    def test_synthetic_simulation_does_not_forward(self):
        data = self.client.get("/simulation").json()
        self.assertEqual(data["upstream_calls"], 0)
        self.assertEqual(
            {r["decision"] for r in data["results"]},
            {"ALLOW", "MONITOR", "STEP_UP", "BLOCK"},
        )
        self.assertFalse(any(r["executed"] for r in data["results"]))

    def test_size_cors_and_health(self):
        self.assertEqual(
            self.client.post("/policy", content=b"x" * 17000).status_code, 413
        )
        response = self.client.get(
            "/health", headers={"Origin": "https://untrusted.example"}
        )
        self.assertEqual(response.status_code, 200)
        self.assertNotIn("access-control-allow-origin", response.headers)
        self.assertEqual(self.client.get("/ready").status_code, 200)

    def test_private_api_requires_operator(self):
        with (
            patch.object(api, "MODE", "enterprise"),
            patch.dict(os.environ, {"NST_ADMIN_TOKEN": "test-only"}),
        ):
            self.assertEqual(self.client.get("/snapshot").status_code, 401)
            self.assertEqual(self.client.get("/simulation").status_code, 401)
            self.assertEqual(self.client.post("/policy", json={}).status_code, 401)

    def test_private_policy_update_and_stale_revision(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "grants.json"
            path.write_text('{"finance":["list_invoices"]}')
            original = hashlib.sha256(path.read_bytes()).hexdigest()

            def catalogue(name):
                return {"finance": {}} if name == "agents" else {"list_invoices": {}}

            with (
                patch.object(api, "MODE", "enterprise"),
                patch.object(api, "POLICY", path),
                patch.dict(os.environ, {"NST_ADMIN_TOKEN": "test-only"}),
                patch("neurosymbiotrust.catalog.load", side_effect=catalogue),
            ):
                headers = {"Authorization": "Bearer test-only", "If-Match": original}
                self.assertEqual(
                    self.client.post(
                        "/policy", json={"finance": ["unknown"]}, headers=headers
                    ).status_code,
                    400,
                )
                self.assertEqual(
                    self.client.post(
                        "/policy", json={"finance": []}, headers=headers
                    ).status_code,
                    200,
                )
                self.assertEqual(json.loads(path.read_text()), {"finance": []})
                self.assertEqual(
                    self.client.post(
                        "/policy", json={"finance": ["list_invoices"]}, headers=headers
                    ).status_code,
                    409,
                )

    def test_rate_limit_is_bounded(self):
        for _ in range(120):
            self.client.get("/health")
        self.assertEqual(self.client.get("/health").status_code, 429)
        self.assertLessEqual(len(api.rate), 4096)
        self.assertLessEqual(len(next(iter(api.rate.values()))), 120)
