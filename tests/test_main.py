from agentkit.__main__ import main
from agentkit.models import Script
from agentkit.types import Call


def test_a_talk(monkeypatch, capsys):
    lines = iter(["what is 6*7", "thanks", ""])
    monkeypatch.setattr("builtins.input", lambda _: next(lines))
    model = Script(Call("calculate", {"formula": "6*7"}), "It is 42.", "Welcome!")
    main([], model)
    out = capsys.readouterr().out
    assert "calculate(formula='6*7')" in out and "-> 42" in out and "Welcome!" in out
    assert [m.text for m in model.seen[2]][1:] == ["what is 6*7", "It is 42.", "thanks"]
