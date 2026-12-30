import pytest

from agentkit.agent import Agent
from agentkit.models import Script
from agentkit.team import as_tool, together
from agentkit.types import Call

from test_agent import add


def test_a_boss_and_a_helper():
    maths = Agent(Script(Call("add", {"a": 20, "b": 22}), lambda ms: ms[-1].text), [add])
    boss = Agent(Script(Call("maths", {"task": "20+22"}), lambda ms: f"The answer is {ms[-1].text}"), [as_tool(maths, "maths", "Calculates")])
    assert boss.run("?").text == "The answer is 42"


def test_a_helper_that_fails():
    boss = Agent(Script(Call("maths", {"task": "x"}), lambda ms: ms[-1].text), [as_tool(Agent(Script()), "maths", "x")])
    assert "maths did not finish" in boss.run("?").text


def test_together():
    got = together({"a": Agent(Script("1")), "b": Agent(Script("2"))}, "x")
    assert {k: v.text for k, v in got.items()} == {"a": "1", "b": "2"}


def test_names():
    with pytest.raises(ValueError):
        as_tool(None, "my helper", "x")


def test_vote():
    from agentkit.team import vote
    assert vote(["Lahore.", "Karachi", "lahore"]) == ("Lahore.", 2, 3) and vote(["a", "b"]) == ("a", 1, 2)
