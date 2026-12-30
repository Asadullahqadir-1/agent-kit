from agentkit.types import Message


def test_short():
    assert Message("user", "x" * 100).short(10) == "x" * 9 + "…" and Message("user", "hi").short() == "hi"
