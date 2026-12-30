"""Short memory: the talk. Long memory: facts in a small database."""
import re
import sqlite3
import threading
import time

from .types import Message


class Talk:
    """The last messages word for word. Older ones become a summary."""

    def __init__(self, letters=6000, summarise=None):
        self.letters, self.messages, self.summary = letters, [], ""
        self.summarise = summarise or (lambda old, ms: (old + "\n" + "\n".join(f"{m.role}: {m.short(120)}" for m in ms)).strip()[-1500:])

    def add(self, *messages):
        self.messages += [m for m in messages if m.text and m.role in ("user", "assistant")]
        out = []
        while len(self.messages) > 2 and sum(len(m.text) for m in self.messages) > self.letters:
            out.append(self.messages.pop(0))
        if out:
            self.summary = self.summarise(self.summary, out)

    def history(self):
        first = [Message("system", f"What was said before:\n{self.summary}")] if self.summary else []
        return first + self.messages
