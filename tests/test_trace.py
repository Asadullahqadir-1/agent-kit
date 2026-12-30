import json

from agentkit.agent import Agent
from agentkit.models import Script
from agentkit.trace import Trace
from agentkit.types import Call

from test_agent import add


def run(trace):
    Agent(Script(Call("add", {"a": 1, "b": 2}), Call("add", {}), "3"), [add], trace=trace).run("x")


def test_events(tmp_path):
    t = Trace(tmp_path / "runs" / "a.jsonl", clock=lambda: 5)
    run(t)
    lines = [json.loads(x) for x in (tmp_path / "runs" / "a.jsonl").read_text().splitlines()]
    assert [e["what"] for e in lines] == ["call", "result", "call", "result", "answer"] and [e["ok"] for e in lines if e["what"] == "result"] == [True, False]


def test_story():
    from agentkit.trace import numbers, story
    t = Trace(clock=iter([1, 2, 3, 4, 9]).__next__)
    run(t)
    assert story(t.events) == "1. add(a=1, b=2)\n   -> 3\n2. add()\n   !! Error: add needs a, b\n3. says: 3"
    assert numbers(t.events) == {"tool calls": 2, "mistakes": 1, "used": {"add": 2}, "seconds": 8}


def test_watch():
    seen = []
    run(Trace(watch=lambda e: seen.append(e["what"])))
    assert seen == ["call", "result", "call", "result", "answer"]
