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
