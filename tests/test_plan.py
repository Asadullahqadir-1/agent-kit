import pytest

from agentkit.plan import Step, order, read_plan


def test_json_plan():
    got = read_plan('Here: [{"what": "search"}, {"what": "write", "needs": [1]}] ok')
    assert [(s.what, s.needs) for s in got] == [("search", []), ("write", [1])]


def test_list_plan():
    assert [(s.what, s.needs) for s in read_plan("Plan:\n1. search\n2) write")] == [("search", []), ("write", [1])]


def test_order():
    assert order([Step("a"), Step("b"), Step("c", [1, 2])]) == [[1, 2], [3]]
    with pytest.raises(ValueError, match="wait"):
        order([Step("a", [2]), Step("b", [1])])
    with pytest.raises(ValueError, match="exist"):
        order([Step("a", [5])])
