"""Verify internal Ed25519 evidence using a separately obtained public key."""

import argparse
import json
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from neurosymbiotrust.receipts import args_digest, canonical


def verify(row, public):
    receipt = row["receipt"]
    claims = receipt["claims"]
    body = {
        k: v for k, v in row.items() if k not in {"receipt", "mac", "seq", "prev", "ts"}
    }
    public.verify(bytes.fromhex(receipt["signature"]), canonical(claims))
    if claims != {"purpose": "decision", "digest": args_digest(body)}:
        raise ValueError("Decision content differs from signed evidence")
    approval = row.get("approval_receipt")
    if approval:
        public.verify(
            bytes.fromhex(approval["signature"]), canonical(approval["claims"])
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("journal", type=Path)
    parser.add_argument("public_key", help="Pinned Ed25519 public key in hex")
    args = parser.parse_args()
    key = Ed25519PublicKey.from_public_bytes(bytes.fromhex(args.public_key))
    signed = legacy = 0
    with args.journal.open(encoding="utf8") as stream:
        for line in stream:
            row = json.loads(line)
            if "receipt" not in row:
                legacy += 1
                continue
            verify(row, key)
            signed += 1
    if not signed:
        raise SystemExit("No signed decisions found")
    print(f"Verified {signed} signed decisions; {legacy} unsigned records not attested")
