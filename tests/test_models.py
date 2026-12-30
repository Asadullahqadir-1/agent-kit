import pytest

from agentkit.models import ModelError, Script
from agentkit.types import Call


def test_script():
    m = Script(Call("f", {"a": 1}), "done", lambda ms: f"you said {ms[0]}")
    assert m([]).calls[0].tool == "f" and m([]).text == "done" and m(["hello"]).text == "you said hello"


def test_the_script_ends():
    with pytest.raises(ModelError):
        Script()([])
