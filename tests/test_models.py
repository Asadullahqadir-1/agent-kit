import pytest

from agentkit.models import ModelError, Script
from agentkit.types import Call


def test_script():
    m = Script(Call("f", {"a": 1}), "done", lambda ms: f"you said {ms[0]}")
    assert m([]).calls[0].tool == "f" and m([]).text == "done" and m(["hello"]).text == "you said hello"


def test_the_script_ends():
    with pytest.raises(ModelError):
        Script()([])


def test_ollama():
    from agentkit.models import Ollama
    from agentkit.types import Message
    sent = []

    def send(body):
        sent.append(body)
        return {"message": {"content": "", "tool_calls": [{"function": {"name": "add", "arguments": {"a": 1}}}]}}
    got = Ollama("m", send=send)([Message("user", "1+1"), Message("assistant", "", [Call("add", {"a": 0})]), Message("tool", "0", tool="add")], [{"x": 1}])
    assert got.calls == [Call("add", {"a": 1})]
    assert sent[0]["messages"][1]["tool_calls"][0]["function"]["name"] == "add" and sent[0]["messages"][2]["tool_name"] == "add"


def test_written_calls():
    from agentkit.models import ReadsText, calls_in
    text = 'I will add. <tool_call>{"name": "add", "arguments": {"a": {"b": 1}}}</tool_call>'
    assert calls_in(text, {"add"}) == ([Call("add", {"a": {"b": 1}})], "I will add.")
    assert calls_in('{"name": "Ali"}', {"add"}) == ([], '{"name": "Ali"}')
    got = ReadsText(Script(text))([], [{"function": {"name": "add"}}])
    assert got.calls and got.text == "I will add."


def test_patient():
    from agentkit.models import Patient
    waits = []
    assert Patient(Script(ModelError("a"), ModelError("b"), "ok"), sleep=waits.append)([]).text == "ok" and waits == [1, 2]
    with pytest.raises(ModelError):
        Patient(Script(ModelError("a"), ModelError("b")), times=2, sleep=waits.append)([])
