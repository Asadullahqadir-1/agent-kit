"""The loop that makes an agent out of a model."""
from dataclasses import dataclass, field

from .approve import Approval
from .limits import in_time, shorten
from .models import ModelError
from .tools import Toolbox, ToolError, check
from .trace import Trace
from .types import Message


@dataclass
class Result:
    text: str
    why: str                              # done, steps, stopped, error
    messages: list = field(default_factory=list)
    steps: int = 0

    @property
    def ok(self):
        return self.why == "done"


class Agent:
    def __init__(self, model, tools=(), rules="You are a helpful assistant. Use the tools when you need facts.", max_steps=12, max_result=4000, tool_seconds=60, approval=None, trace=None):
        self.tool_seconds, self.approval, self.trace = tool_seconds, approval or Approval(), trace or Trace()
        self.model, self.rules, self.max_steps, self.max_result = model, rules, max_steps, max_result
        self.box = tools if isinstance(tools, Toolbox) else Toolbox(tools)

    def use(self, call):
        """Run one tool. A mistake becomes a text for the model, not a crash."""
        try:
            t = self.box.get(call.tool)
            args = check(t, call.args)
            if not self.approval(t, type(call)(call.tool, args)):
                return "Error: a person said no to this. Do not try it again. Explain what you wanted to do."
            got = in_time(lambda: t.run(**args), self.tool_seconds)
        except ToolError as e:
            return f"Error: {e}"
        except Exception as e:
            return f"Error: {call.tool} failed with {type(e).__name__}: {e}"
        return "done" if got is None else shorten(str(got), self.max_result)

    def run(self, task, history=(), budget=None):
        messages, before = [Message("system", self.rules), *history, Message("user", task)], {}
        for step in range(1, self.max_steps + 1):
            if budget and (what := budget.empty()):
                return Result(f"I stopped: the limit for {what} is reached.", "stopped", messages, step - 1)
            try:
                said = self.model(messages, self.box.describe())
            except ModelError as e:
                self.trace.add("error", step=step, text=str(e))
                return Result(f"The model does not answer: {e}", "error", messages, step)
            if budget:
                budget.add(messages, said)
            messages.append(said)
            if not said.calls:
                self.trace.add("answer", step=step, text=said.text)
                return Result(said.text, "done", messages, step)
            for c in said.calls:
                self.trace.add("call", step=step, tool=c.tool, args=c.args)
                key = f"{c.tool} {sorted(c.args.items()) if isinstance(c.args, dict) else c.args}"
                got = self.use(c)
                self.trace.add("result", step=step, tool=c.tool, text=got, ok=not got.startswith("Error:"))
                before.setdefault(key, []).append(got)
                if before[key][-3:] == [got] * 3:
                    messages.append(Message("tool", got, tool=c.tool))
                    return Result(f"I stopped: {c.tool} gave the same result three times.", "stopped", messages, step)
                if before[key][-2:] == [got] * 2:
                    got += "\n(You already did exactly this. Try something else or answer.)"
                messages.append(Message("tool", got, tool=c.tool))
        return Result("I did not finish in the allowed number of steps.", "steps", messages, self.max_steps)
