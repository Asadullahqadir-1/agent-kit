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
