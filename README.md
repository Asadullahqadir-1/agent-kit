# agent-kit

A small framework for AI agents: tools, planning, memory, limits and a person who can say no. Plain Python, no other library, works with free local models through Ollama.

```python
from agentkit.agent import Agent
from agentkit.models import Ollama
from agentkit.tools import tool

@tool
def stock(item: str):
    """How many pieces of an item are in the shop."""
    return {"rice": 40, "tea": 0}.get(item, "unknown item")

print(Agent(Ollama("qwen2.5:7b"), [stock]).run("Do we still have tea?").text)
```

See a whole run without any model: `python examples/notes_agent.py`. Talk to an agent: `python -m agentkit --folder NOTES`.

## What is inside

| File | What it gives you |
| --- | --- |
| `tools.py` | a function becomes a tool, wrong arguments go back to the model as a clear text |
| `agent.py` | the loop: ask, use tools, repeat. Stops circles |
| `limits.py` | a budget for calls, letters and time, slow tools are cut off |
| `approve.py` | risky tools need a clear yes from a person, for this one call only |
| `memory.py` | a talk that does not grow for ever, facts that stay for days |
| `plan.py` | steps that wait for each other, a new plan when one fails |
| `team.py` | an agent as a tool of another agent, several at once, a vote |
| `form.py` | answers that fit a dataclass |
| `trace.py` | every step written down, readable as a story |
| `evaluate.py` | tasks with checks, repeated, to see agents that are right only sometimes |
| `models.py` | Ollama, patience when it is away, and `Script`, a pretend model for tests |

## Two rules it follows

1. **Without a person, nothing risky happens.** A risky tool is refused unless somebody is asked and says yes.
2. **A mistake is a message, not a crash.** The model reads what went wrong and can repair it.

## Limits

- The tests use a pretend model. How good a real agent is depends on the model you choose, so measure it with `evaluate.py`.
- A tool that is too slow is no longer waited for, but Python cannot kill its thread.
- The search in the long memory is by words, not by meaning.
