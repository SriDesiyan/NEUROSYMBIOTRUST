"""Single-writer journal with a separately protected latest-head file."""

import hashlib
import hmac
import json
import os
import threading
import time
from pathlib import Path


def encode(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode()


class Journal:
    def __init__(self, path, anchor, key):
        self.path, self.anchor, self.key = Path(path), Path(anchor), key
        if len(key) < 32 or self.path.resolve() == self.anchor.resolve():
            raise ValueError("Separate anchor and 32-byte minimum key required")
        self.lock = threading.Lock()
        self.seq, self.head = self.verify()

    @classmethod
    def from_env(cls):
        return cls(
            os.environ["AUDIT_LOG"],
            os.environ["AUDIT_ANCHOR"],
            bytes.fromhex(os.environ["AUDIT_KEY"]),
        )

    def sign(self, value):
        return hmac.new(self.key, encode(value), hashlib.sha256).hexdigest()

    def verify(self):
        seq, head = 0, "0" * 64
        if self.path.exists():
            with self.path.open("rb") as stream:
                for line in stream:
                    row = json.loads(line)
                    mac = row.pop("mac")
                    seq += 1
                    if (
                        row["seq"] != seq - 1
                        or row["prev"] != head
                        or not hmac.compare_digest(mac, self.sign(row))
                    ):
                        raise ValueError(f"Audit chain mismatch at line {seq}")
                    head = mac
        if self.anchor.exists() or seq:
            if self.anchor.read_text() != head:
                raise ValueError("Audit checkpoint mismatch")
        return seq, head

    def append(self, event):
        with self.lock:
            row = dict(**event, seq=self.seq, prev=self.head, ts=time.time())
            mac = self.sign(row)
            with self.path.open("ab") as stream:
                stream.write(encode(dict(row, mac=mac)) + b"\n")
                stream.flush()
                os.fsync(stream.fileno())
            temp = self.anchor.with_name(self.anchor.name + ".next")
            temp.write_text(mac)
            temp.replace(self.anchor)
            self.seq, self.head = self.seq + 1, mac


if __name__ == "__main__":
    import sys

    if len(sys.argv) == 3 and sys.argv[1] == "verify":
        os.environ["AUDIT_LOG"] = sys.argv[2]
    print("Verified records:", Journal.from_env().seq)
