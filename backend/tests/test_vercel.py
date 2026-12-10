import json
import os
from pathlib import Path
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient
from neurosymbiotrust import api

REPO = Path(__file__).resolve().parents[2]
BUNDLED = REPO / "backend/bundled"
MIRRORED = [
    "policies/grants.json",
    "reports/baseline/replay_results.json",
    "reports/optimized/replay_results.json",
    "reports/release/replay_results.json",
]


class VercelServices(unittest.TestCase):
    def setUp(self):
        api.rate.clear()
        self.client = TestClient(api.app)

    def test_routes_served_bare_and_under_public_prefix(self):
        for path in ("/health", "/ready", "/snapshot", "/simulation"):
            bare = self.client.get(path)
            prefixed = self.client.get("/api" + path)
            self.assertEqual(bare.status_code, 200, path)
            self.assertEqual(prefixed.status_code, 200, "/api" + path)
            self.assertEqual(bare.json(), prefixed.json())
        self.assertEqual(self.client.post("/api/policy", json={}).status_code, 403)

    def test_prefix_must_be_a_whole_segment(self):
        self.assertEqual(self.client.get("/apihealth").status_code, 404)
        self.assertEqual(self.client.get("/api/api/health").status_code, 404)

    def test_prefixed_docs_point_at_prefixed_schema(self):
        page = self.client.get("/api/docs")
        self.assertEqual(page.status_code, 200)
        self.assertIn("/api/openapi.json", page.text)
        self.assertEqual(self.client.get("/api/openapi.json").status_code, 200)

    def test_bundled_demo_data_matches_canonical_files(self):
        for relative in MIRRORED:
            self.assertEqual(
                (BUNDLED / relative).read_bytes(),
                (REPO / relative).read_bytes(),
                f"backend/bundled/{relative} is stale; copy it from {relative}",
            )

    def test_bundled_root_used_when_repo_data_absent(self):
        with patch.dict(os.environ, {}, clear=False):
            os.environ.pop("NST_ROOT", None)
            with patch.object(api, "REPO_ROOT", REPO / "missing"):
                self.assertEqual(api.data_root(), api.BUNDLED_ROOT)
        policy = json.loads((api.BUNDLED_ROOT / "policies/grants.json").read_bytes())
        self.assertIsInstance(policy, dict)
