from agentkit.agent import Agent
from agentkit.models import Script
from agentkit.types import Call


def add(a: int, b: int):
    """Add two numbers."""
    return a + b


def broken():
    """Always fails."""
    raise RuntimeError("no power")


def test_uses_a_tool_and_answers():
    model = Script(Call("add", {"a": 2, "b": "3"}), lambda ms: f"It is {ms[-1].text}.")
    r = Agent(model, [add]).run("2+3?")
    assert r.text == "It is 5." and r.ok and r.steps == 2


def test_a_mistake_goes_back_to_the_model():
    model = Script(Call("add", {"a": 2}), Call("ad", {}), Call("broken"), "I give up.")
    r = Agent(model, [add, broken]).run("x")
    said = [m.text for m in r.messages if m.role == "tool"]
    assert "needs b" in said[0] and "There are: add, broken" in said[1] and "RuntimeError: no power" in said[2]


def test_it_ends():
    r = Agent(Script(*[Call("add", {"a": 1, "b": i}) for i in range(9)]), [add], max_steps=3).run("x")
    assert r.why == "steps" and r.steps == 3


def test_circles():
    same = Call("add", {"a": 1, "b": 1})
    r = Agent(Script(same, same, same, same), [add]).run("x")
    assert r.why == "stopped" and r.steps == 3 and "already did" in r.messages[-3].text


def test_a_slow_tool():
    import time

    def sleep():
        """Sleeps."""
        time.sleep(5)
    a = Agent(Script(Call("sleep"), "ok"), [sleep], tool_seconds=.05)
    assert "longer than 0.05" in a.run("x").messages[-2].text


def test_budget():
    from agentkit.limits import Budget
    calls = lambda: Script(*[Call("add", {"a": 1, "b": i}) for i in range(9)])
    assert "model calls" in Agent(calls(), [add]).run("x", budget=Budget(calls=2)).text
    now = iter(range(0, 100, 10))
    r = Agent(calls(), [add]).run("x", budget=Budget(seconds=25, clock=lambda: next(now)))
    assert "seconds" in r.text and r.steps == 2


def test_model_is_gone():
    r = Agent(Script(), [add]).run("x")
    assert r.why == "error" and "does not answer" in r.text
