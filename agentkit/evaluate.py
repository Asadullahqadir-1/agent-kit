"""Tasks with a check. Run them after every change of the rules or the model."""
from dataclasses import dataclass, field


@dataclass
class Case:
    task: str
    check: object                       # a text that must be in the answer, or a function of the result
    must_use: list = field(default_factory=list)
    never_use: list = field(default_factory=list)


def judge(case, result):
    """The reason why it failed, or None."""
    used = [c.tool for m in result.messages for c in m.calls]
    if not result.ok:
        return f"did not finish ({result.why})"
    if missing := [t for t in case.must_use if t not in used]:
        return f"did not use {missing[0]}"
    if bad := [t for t in case.never_use if t in used]:
        return f"used {bad[0]}"
    good = case.check(result) if callable(case.check) else str(case.check).lower() in result.text.lower()
    return None if good else f"wrong answer: {result.text[:80]}"


def run(make_agent, cases, times=1):
    """A new agent for every try. An agent that is right only sometimes shows here."""
    rows = []
    for c in cases:
        why = [judge(c, make_agent().run(c.task)) for _ in range(times)]
        rows.append({"task": c.task, "right": why.count(None), "of": times, "why": next((w for w in why if w), "")})
    return rows


def table(rows):
    good, all_ = sum(r["right"] for r in rows), sum(r["of"] for r in rows)
    return "\n".join([f"{'ok ' if r['right'] == r['of'] else 'BAD'} {r['right']}/{r['of']}  {r['task'][:50]}  {r['why']}".rstrip() for r in rows] + [f"{good} of {all_} right"])
