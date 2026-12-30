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
