"""Keep a run on disk, so that it can go on after a break."""
import json
from pathlib import Path

from .types import Call, Message


def dump(messages, path):
    rows = [{"role": m.role, "text": m.text, "tool": m.tool, "calls": [{"tool": c.tool, "args": c.args} for c in m.calls]} for m in messages]
    tmp = Path(str(path) + ".new")
    tmp.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(path)                    # a crash while writing never leaves half a file


def load(path):
    return [Message(r["role"], r["text"], [Call(**c) for c in r["calls"]], r["tool"]) for r in json.loads(Path(path).read_text(encoding="utf-8"))]
