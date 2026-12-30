"""Limits keep an agent small, cheap and safe."""
import threading
import time


def shorten(text, most=4000):
    """Keep the start and the end, say how much is missing."""
    if len(text) <= most:
        return text
    a, b = most * 2 // 3, most // 3
    return f"{text[:a]}\n... {len(text) - a - b} letters left out ...\n{text[-b:]}"


class TooSlow(Exception):
    pass


def in_time(f, seconds):
    """Run f, but do not wait longer than this. The thread itself cannot be killed, it only stops being waited for."""
    box = {}

    def work():
        try:
            box["ok"] = f()
        except BaseException as e:
            box["bad"] = e
    t = threading.Thread(target=work, daemon=True)
    t.start()
    t.join(seconds)
    if t.is_alive():
        raise TooSlow(f"took longer than {seconds} seconds")
    if "bad" in box:
        raise box["bad"]
    return box["ok"]


class Budget:
    """Counts what a run uses. None means no limit."""

    def __init__(self, calls=None, letters=None, seconds=None, clock=time.monotonic):
        self.most = {"model calls": calls, "letters": letters, "seconds": seconds}
        self.clock, self.start = clock, clock()
        self.used = {"model calls": 0, "letters": 0, "seconds": 0}

    def add(self, messages, said):
        self.used["model calls"] += 1
        self.used["letters"] += sum(len(m.text) for m in messages) + len(said.text)

    def empty(self):
        """The name of the limit that is reached, or None."""
        self.used["seconds"] = self.clock() - self.start
        return next((k for k, most in self.most.items() if most is not None and self.used[k] >= most), None)
