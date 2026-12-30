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


class Worker:
    def __init__(self, bad=()):
        self.bad, self.tasks = set(bad), []

    def run(self, task):
        from agentkit.agent import Result
        self.tasks.append(task)
        name = task.split("\n")[0]
        return Result("no" if name in self.bad else name.upper(), "error" if name in self.bad else "done")


def test_results_travel_to_the_next_step():
    from agentkit.models import Script
    from agentkit.plan import Planner
    w = Worker()
    got = Planner(Script('[{"what":"search"},{"what":"write","needs":[1]}]'), w).run("report")
    assert [s.state for s in got] == ["done", "done"] and "Result of 'search': SEARCH" in w.tasks[1]


def test_another_way():
    from agentkit.models import Script
    from agentkit.plan import Planner
    model = Script("1. search\n2. call\n3. write", "1. mail\n2. write")
    got = Planner(model, Worker(["call"])).run("report")
    assert [(s.what, s.state) for s in got] == [("search", "done"), ("call", "failed"), ("mail", "done"), ("write", "done")]
    assert "This failed: call (no)" in model.seen[1][0].text
