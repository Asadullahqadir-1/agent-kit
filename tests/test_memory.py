from agentkit.memory import Talk
from agentkit.types import Message


def test_old_messages_become_a_summary():
    t = Talk(letters=30)
    for i in range(5):
        t.add(Message("user", f"message {i} 1234"))
    assert [m.text[:9] for m in t.history()[1:]] == ["message 3", "message 4"] and "message 0" in t.summary


def test_tool_messages_are_not_kept():
    t = Talk()
    t.add(Message("tool", "x"), Message("assistant", ""), Message("user", "hi"))
    assert len(t.messages) == 1 and t.history()[0].role == "user"


def test_facts(tmp_path):
    from agentkit.memory import Facts
    now = iter(range(100))
    f = Facts(tmp_path / "m.db", clock=lambda: next(now))
    f.add("Asad lives in Gilgit")
    f.add("Asad likes chess")
    f.add("Asad lives in Gilgit")
    g = Facts(tmp_path / "m.db")
    assert g.find("where does Asad live or lives") == ["Asad lives in Gilgit", "Asad likes chess"] and g.find("football") == []
    assert g.forget("Asad likes chess") and not g.forget("nothing") and len(g.find("asad")) == 1


def test_facts_as_tools():
    from agentkit.agent import Agent
    from agentkit.memory import Facts
    from agentkit.models import Script
    from agentkit.types import Call
    f = Facts()
    Agent(Script(Call("remember", {"fact": "The exam is on Monday"}), "ok"), f.tools()).run("x")
    r = Agent(Script(Call("recall", {"question": "when is the exam"}), lambda ms: ms[-1].text), f.tools()).run("x")
    assert r.text == "The exam is on Monday"
