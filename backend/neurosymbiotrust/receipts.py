"""Internal Ed25519 attestation; never substitutes for the Sentinel approver."""

import hashlib
import json
import secrets
import threading
import time

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey


def canonical(data):
    return json.dumps(
        data, sort_keys=True, separators=(",", ":"), allow_nan=False
    ).encode()


class Receipts:
    def __init__(self, seed, clock=time.time):
        self.key = Ed25519PrivateKey.from_private_bytes(seed)
        self.clock = clock
        self.lock = threading.Lock()
        self.pending = {}

    def sign(self, data):
        return {"claims": data, "signature": self.key.sign(canonical(data)).hex()}

    def issue(self, binding):
        now = self.clock()
        claims = dict(
            binding,
            purpose="confirmed-step-up",
            nonce=secrets.token_hex(16),
            issued=now,
            expires=now + 25,
        )
        receipt = self.sign(claims)
        with self.lock:
            self.pending = {k: v for k, v in self.pending.items() if v > now}
            if len(self.pending) >= 1024:
                raise ValueError("Approval capacity exhausted")
            self.pending[claims["nonce"]] = claims["expires"]
        return receipt

    def consume(self, receipt, binding):
        claims = receipt["claims"]
        self.key.public_key().verify(
            bytes.fromhex(receipt["signature"]), canonical(claims)
        )
        expected = {
            k: v
            for k, v in claims.items()
            if k not in {"purpose", "issued", "expires", "nonce"}
        }
        with self.lock:
            expiry = self.pending.pop(claims["nonce"], None)
            return (
                claims["purpose"] == "confirmed-step-up"
                and expected == binding
                and expiry == claims["expires"]
                and claims["issued"] <= self.clock() < claims["expires"]
            )


def args_digest(args):
    return hashlib.sha256(canonical(args)).hexdigest()
