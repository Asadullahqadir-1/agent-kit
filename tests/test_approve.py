from agentkit.agent import Agent
from agentkit.approve import Approval, ask_in_terminal
from agentkit.models import Script
from agentkit.tools import tool
from agentkit.types import Call

sent = []


@tool(risky=True)
def send(to: str, text: str):
    """Send a message."""
    sent.append((to, text))


def run(approval=None):
    sent.clear()
    return Agent(Script(Call("send", {"to": "Ali", "text": "hi"}), "end"), [send], approval=approval).run("x")


def test_without_a_person_nothing_risky_happens():
    assert "said no" in run().messages[-2].text and sent == []


def test_yes():
    a = Approval(lambda c: c.args["to"] == "Ali")
    run(a)
    assert sent == [("Ali", "hi")] and a.log == [("send", {"to": "Ali", "text": "hi"}, True)]


def test_only_a_clear_yes_counts(monkeypatch, capsys):
    for said, ok in (("yes", True), ("y", False), ("", False), ("YES ", True)):
        monkeypatch.setattr("builtins.input", lambda _: said)
        assert ask_in_terminal(Call("send", {"to": "Ali"})) is ok
    assert "to = 'Ali'" in capsys.readouterr().out
