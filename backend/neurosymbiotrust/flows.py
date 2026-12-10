"""Short-lived evidence of exact structured values disclosed by the broker."""

import hashlib
import hmac
import secrets
import threading
import time
from collections import OrderedDict


class FlowIndex:
    def __init__(self, capacity=4096, ttl=900, clock=time.monotonic):
        self.key = secrets.token_bytes(32)
        self.capacity, self.ttl, self.clock = capacity, ttl, clock
        self.entries = OrderedDict()
        self.lock = threading.Lock()

    def _keys(self, value):
        pending = [value]
        found = set()
        while pending:
            item = pending.pop()
            if isinstance(item, dict):
                pending.extend(item.values())
            elif isinstance(item, list):
                pending.extend(item)
            elif isinstance(item, str) and 16 <= len(item) <= 65536:
                found.add(hmac.digest(self.key, item.encode(), hashlib.sha256))
        return found

    def _expire(self, now):
        while self.entries and next(iter(self.entries.values()))[0] <= now:
            self.entries.popitem(last=False)

    def observe(self, value, agent, resource):
        keys = self._keys(value)
        with self.lock:
            now = self.clock()
            self._expire(now)
            for key in keys:
                owners = self.entries.pop(key, (0, {}))[1]
                owners[agent] = resource
                self.entries[key] = now + self.ttl, owners
                if len(self.entries) > self.capacity:
                    self.entries.popitem(last=False)

    def foreign_source(self, args, agent):
        keys = self._keys(args)
        with self.lock:
            self._expire(self.clock())
            for key in keys:
                entry = self.entries.get(key)
                if entry:
                    for owner, resource in entry[1].items():
                        if owner != agent:
                            return resource
        return None
