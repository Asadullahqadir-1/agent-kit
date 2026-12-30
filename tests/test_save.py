from agentkit.agent import Agent
from agentkit.models import Script
from agentkit.save import dump, load
from agentkit.types import Call

from test_agent import add


def test_go_on(tmp_path):
    first = Agent(Script(Call("add", {"a": 1, "b": 1}), "It is 2"), [add]).run("1+1")
    dump(first.messages, tmp_path / "a.json")
    old = load(tmp_path / "a.json")
    assert old == first.messages
    model = Script("Still 2")
    assert Agent(model, [add]).run("again?", history=old[1:]).text == "Still 2" and len(model.seen[0]) == len(old) + 1
