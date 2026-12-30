"""What did the agent do, and why? One JSON line per event."""
import json
import time
from pathlib import Path


class Trace:
    def __init__(self, path=None, clock=time.time, watch=None):
        self.watch = watch                # called with every event
        self.path, self.clock, self.events = Path(path) if path else None, clock, []
        if self.path:
            self.path.parent.mkdir(parents=True, exist_ok=True)

    def add(self, what, **more):
        e = {"at": round(self.clock(), 3), "what": what, **more}
        self.events.append(e)
        if self.watch:
            self.watch(e)
        if self.path:
            with self.path.open("a", encoding="utf-8") as f:
                f.write(json.dumps(e, ensure_ascii=False, default=str) + "\n")


def story(events):
    out = []
    for e in events:
        if e["what"] == "call":
            out.append(f"{e['step']}. {e['tool']}({', '.join(f'{k}={v!r}' for k, v in e['args'].items())})")
        elif e["what"] == "result":
            first = e["text"].split("\n")[0]
            out.append(f"   {'->' if e['ok'] else '!!'} {first[:100]}")
        elif e["what"] == "answer":
            out.append(f"{e['step']}. says: {e['text']}")
    return "\n".join(out)


def numbers(events):
    results = [e for e in events if e["what"] == "result"]
    used = {}
    for e in results:
        used[e["tool"]] = used.get(e["tool"], 0) + 1
    return {"tool calls": len(results), "mistakes": sum(not e["ok"] for e in results), "used": used, "seconds": round(events[-1]["at"] - events[0]["at"], 3) if events else 0}
