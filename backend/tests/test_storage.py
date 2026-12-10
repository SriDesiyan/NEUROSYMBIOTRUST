import copy
import json
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from neurosymbiotrust.engine import Policies
from neurosymbiotrust.journal import Journal


class Storage(unittest.TestCase):
    def test_reload(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "grants"
            path.write_text('{"a":["read"]}')
            policy = Policies(path)
            snapshot = lambda: policy.snapshot({"read": {}}, {"a": {}})
            old = snapshot()
            path.write_text('{"a":["unknown"]}')
            self.assertEqual(snapshot(), old)
            path.write_text('{"a":[]}')
            self.assertNotEqual(snapshot(), old)

    def test_concurrent_append_and_tampering(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "events"
            journal = Journal(path, Path(d) / "tip", bytes(32))
            with ThreadPoolExecutor(4) as pool:
                list(pool.map(journal.append, [{"n": i} for i in range(20)]))
            self.assertEqual(journal.verify()[0], 20)
            rows = [json.loads(line) for line in path.read_text().splitlines()]
            modified = copy.deepcopy(rows)
            modified[0]["n"] = -1
            for changed in [modified, rows[1:], rows[:2] + rows, rows[::-1], rows[:-1]]:
                path.write_text("".join(json.dumps(row) + "\n" for row in changed))
                with self.assertRaises(ValueError):
                    journal.verify()
