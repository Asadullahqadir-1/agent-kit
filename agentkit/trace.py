"""What did the agent do, and why? One JSON line per event."""
import json
import time
from pathlib import Path


class Trace:
    def __init__(self, path=None, clock=time.time):
        self.path, self.clock, self.events = Path(path) if path else None, clock, []
        if self.path:
            self.path.parent.mkdir(parents=True, exist_ok=True)

    def add(self, what, **more):
        e = {"at": round(self.clock(), 3), "what": what, **more}
        self.events.append(e)
        if self.path:
            with self.path.open("a", encoding="utf-8") as f:
                f.write(json.dumps(e, ensure_ascii=False, default=str) + "\n")
