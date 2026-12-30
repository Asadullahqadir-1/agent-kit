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
