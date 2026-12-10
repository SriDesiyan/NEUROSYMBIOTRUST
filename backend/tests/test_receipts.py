import unittest
from concurrent.futures import ThreadPoolExecutor

from cryptography.exceptions import InvalidSignature
from neurosymbiotrust.receipts import Receipts


class ApprovalTests(unittest.TestCase):
    def setUp(self):
        self.now = [100]
        self.signer = Receipts(bytes(range(32)), clock=lambda: self.now[0])
        self.binding = dict(
            agent="finance",
            session="s1",
            request="r1",
            tool="transfer",
            resource="account",
            args_digest="a" * 64,
            policy="v1",
            scope="write",
        )

    def test_replay_is_atomic(self):
        receipt = self.signer.issue(self.binding)
        with ThreadPoolExecutor(8) as pool:
            results = list(
                pool.map(
                    lambda _: self.signer.consume(receipt, self.binding), range(16)
                )
            )
        self.assertEqual(results.count(True), 1)

    def test_binding_change_denied(self):
        for field in self.binding:
            with self.subTest(field=field):
                receipt = self.signer.issue(self.binding)
                self.assertFalse(
                    self.signer.consume(receipt, self.binding | {field: "other"})
                )

    def test_expiry_and_signature(self):
        receipt = self.signer.issue(self.binding)
        self.now[0] += 26
        self.assertFalse(self.signer.consume(receipt, self.binding))
        receipt["claims"]["expires"] += 100
        with self.assertRaises(InvalidSignature):
            self.signer.consume(receipt, self.binding)
