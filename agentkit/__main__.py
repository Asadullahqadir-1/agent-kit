"""python -m agentkit [--model qwen2.5:7b] [--folder NOTES] [--memory facts.db]"""
import argparse

from .agent import Agent
from .approve import Approval, ask_in_terminal
from .memory import Facts, Talk
from .models import Ollama, Patient, ReadsText
from .ready import Folder, calculate, days_between, today
from .trace import Trace, story
from .types import Message


def build(model, folder=None, memory=":memory:", ask=ask_in_terminal):
    tools = [calculate, days_between, today(), *Facts(memory).tools(), *(Folder(folder).tools() if folder else [])]
    return Agent(model, tools, approval=Approval(ask), trace=Trace(watch=lambda e: e["what"] != "answer" and print("  " + story([e]).strip())))


def main(args=None, model=None):
    p = argparse.ArgumentParser(prog="agentkit")
    p.add_argument("--model", default="qwen2.5:7b")
    p.add_argument("--folder")
    p.add_argument("--memory", default=":memory:")
    o = p.parse_args(args)
    agent, talk = build(model or Patient(ReadsText(Ollama(o.model))), o.folder, o.memory), Talk()
    print("An empty line ends the talk.")
    while task := input("you> ").strip():
        r = agent.run(task, talk.history())
        print(r.text)
        talk.add(Message("user", task), Message("assistant", r.text))


if __name__ == "__main__":
    main()
