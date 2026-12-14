"""Bounded SSE snapshots and timings for one chat generation."""
import asyncio
import json
from time import perf_counter


class Generation:
    def __init__(self, policy):
        self.policy = policy
        self.text = ""
        self.speech = ""
        self.changed = asyncio.Event()
        self.start = perf_counter()
        self.timings = {}
        self.route = ""

    def measure(self, name, start):
        if self.policy.diagnostics:
            self.timings[name] = round((perf_counter() - start) * 1000)

    def first(self, name):
        if name not in self.timings:
            self.measure(name, self.start)

    def notify(self):
        self.changed.set()
        self.changed = asyncio.Event()


def event(name, data):
    return f"event: {name}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"
