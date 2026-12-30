"""Shows a whole run without any model: python examples/notes_agent.py
The "model" is a script here. Put Ollama() in its place to use a real one."""
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from agentkit.agent import Agent
from agentkit.approve import Approval
from agentkit.models import Script
from agentkit.ready import Folder, calculate
from agentkit.trace import numbers, story
from agentkit.types import Call


def main():
    with tempfile.TemporaryDirectory() as d:
        Path(d, "shopping.txt").write_text("rice 900\noil 1450\ntea 620\n")
        model = Script(Call("list_files"), Call("read_file", {"name": "shopping.txt"}), Call("calculate", {"formula": "900 + 1450 + 620"}),
                       lambda ms: Call("write_file", {"name": "total.txt", "text": f"Total: {ms[-1].text} rupees"}), "The total is 2970 rupees. I wrote it to total.txt.")
        agent = Agent(model, [calculate, *Folder(d).tools()], approval=Approval(lambda call: True))
        result = agent.run("Add up my shopping list and save the total.")
        print(story(agent.trace.events))
        print(numbers(agent.trace.events))
        return result, Path(d, "total.txt").read_text()


if __name__ == "__main__":
    main()
