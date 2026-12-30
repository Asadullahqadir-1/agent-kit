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


class Facts:
    """Facts with a date. Search is by words, new facts first when equal."""

    def __init__(self, path=":memory:", clock=time.time):
        self.db, self.clock, self.lock = sqlite3.connect(path, check_same_thread=False), clock, threading.Lock()      # tools run in other threads
        self.db.execute("create table if not exists fact(id integer primary key, text text unique, at real)")

    def add(self, text):
        with self.lock:
            self.db.execute("insert into fact(text, at) values(?, ?) on conflict(text) do update set at = excluded.at", (text.strip(), self.clock()))
            self.db.commit()

    def forget(self, text):
        with self.lock:
            n = self.db.execute("delete from fact where text = ?", (text.strip(),)).rowcount
            self.db.commit()
        return n > 0

    def find(self, question, k=5):
        want = {w for w in re.findall(r"\w+", question.lower()) if len(w) > 2}
        with self.lock:
            facts = self.db.execute("select text, at from fact").fetchall()
        rows = [(len(want & set(re.findall(r"\w+", t.lower()))), at, t) for t, at in facts]
        return [t for n, _, t in sorted(rows, reverse=True) if n][:k]

    def tools(self):
        """The same as tools, so that the agent can decide itself."""
        def remember(fact: str):
            """Keep a fact about the user or the task for later days."""
            self.add(fact)
            return "kept"

        def recall(question: str):
            """Look for facts that were kept before."""
            return "\n".join(self.find(question)) or "nothing found"
        return [remember, recall]
