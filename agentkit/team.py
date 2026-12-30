"""An agent can be a tool of another agent."""
import re
from concurrent.futures import ThreadPoolExecutor

from .tools import Tool


def as_tool(agent, name, what):
    """The other agent sees only the task, not the whole talk."""
    def run(task):
        got = agent.run(task)
        return got.text if got.ok else f"{name} did not finish: {got.text}"
    if not re.fullmatch(r"[a-z_]\w*", name):
        raise ValueError("the name must be one simple word")
    return Tool(name, what, {"type": "object", "properties": {"task": {"type": "string", "description": "Everything the helper needs to know"}}, "required": ["task"]}, run)


def together(agents, task):
    """All agents get the same task at the same time. Answers by name."""
    with ThreadPoolExecutor(max(1, len(agents))) as pool:
        return {n: r for n, r in zip(agents, pool.map(lambda a: a.run(task), agents.values()))}


def vote(answers, same=lambda t: re.sub(r"[\W_]+", " ", t.lower()).strip()):
    """(the winner, how many said it, how many were asked). Equal: the first one wins."""
    count = {}
    for a in answers:
        count.setdefault(same(a), []).append(a)
    best = max(count.values(), key=len)
    return best[0], len(best), len(answers)
