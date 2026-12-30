from agentkit.agent import Agent
from agentkit.evaluate import Case, run, table
from agentkit.models import Script
from agentkit.types import Call

from test_agent import add


def test_cases():
    make = lambda: Agent(Script(Call("add", {"a": 1, "b": 1}), "It is 2"), [add])
    rows = run(make, [Case("1+1", "2", must_use=["add"]), Case("1+1 by heart", "2", never_use=["add"]), Case("1+2", lambda r: "3" in r.text), Case("x", "2", must_use=["search"])], times=2)
    assert [r["right"] for r in rows] == [2, 0, 0, 0] and [r["why"][:9] for r in rows] == ["", "used add", "wrong ans", "did not u"]
    assert table(rows).endswith("2 of 8 right") and table(rows).startswith("ok  2/2  1+1")


def test_not_finished():
    assert "error" in run(lambda: Agent(Script()), [Case("x", "y")])[0]["why"]
