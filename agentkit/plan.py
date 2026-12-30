"""Big tasks: make a list of steps, do them one by one, look at the plan again when something fails."""
import json
import re
from dataclasses import dataclass, field

from .types import Message


@dataclass
class Step:
    what: str
    needs: list = field(default_factory=list)      # numbers of steps that come before
    state: str = "open"                            # open, done, failed
    result: str = ""


def read_plan(text):
    """The plan as JSON, or a numbered list when the model does not manage JSON."""
    m = re.search(r"\[.*\]", text, re.S)
    if m:
        try:
            rows = json.loads(m.group())
            return [Step(r if isinstance(r, str) else r["what"], [] if isinstance(r, str) else [int(n) for n in r.get("needs", [])]) for r in rows]
        except (ValueError, KeyError, TypeError):
            pass
    rows = re.findall(r"^\s*(?:\d+[.)]|[-*])\s+(.+)$", text, re.M)
    return [Step(r.strip(), [i] if i else []) for i, r in enumerate(rows)]


def order(steps):
    """Which steps can run in which round. Refuses circles and steps that do not exist."""
    done, rounds, left = set(), [], set(range(1, len(steps) + 1))
    for i, s in enumerate(steps, 1):
        if any(n not in left or n == i for n in s.needs):
            raise ValueError(f"step {i} needs a step that does not exist")
    while left:
        now = sorted(i for i in left if set(steps[i - 1].needs) <= done)
        if not now:
            raise ValueError(f"steps {sorted(left)} wait for each other")
        rounds.append(now)
        done |= set(now)
        left -= set(now)
    return rounds


MAKE = 'Split the task into the fewest steps that make sense. Answer only with JSON: [{"what": "...", "needs": [numbers of earlier steps]}]\n\nTask: '


class Planner:
    def __init__(self, model, worker, replans=1):
        """worker: an Agent, or anything with run(task) that gives back .ok and .text"""
        self.model, self.worker, self.replans = model, worker, replans

    def make(self, task, more=""):
        steps = read_plan(self.model([Message("user", MAKE + task + more)]).text)
        if not steps:
            raise ValueError("the model did not give a plan")
        order(steps)
        return steps

    def run(self, task):
        steps, old = self.make(task), []
        while True:
            for i in (n for group in order(steps) for n in group):
                s = steps[i - 1]
                known = "\n".join(f"Result of '{x.what}': {x.result}" for x in old + [steps[n - 1] for n in s.needs] if x.state == "done")
                got = self.worker.run(f"{s.what}\n\n{known}".strip())
                s.state, s.result = "done" if got.ok else "failed", got.text
                if not got.ok:
                    break
            bad = next((s for s in steps if s.state == "failed"), None)
            old += [s for s in steps if s.state != "open"]
            if not bad or self.replans == 0:
                break
            self.replans -= 1
            ready = "; ".join(s.what for s in old if s.state == "done") or "nothing"
            steps = self.make(task, f"\nAlready done: {ready}\nThis failed: {bad.what} ({bad.result})\nFind another way for the rest.")
        return old
