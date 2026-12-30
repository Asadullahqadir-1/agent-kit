"""Models. They get the messages and the tools and give back one message."""
import json
import re
import urllib.error
import urllib.request

from .types import Call, Message


class ModelError(Exception):
    """The model could not be reached or answered with nonsense."""


class Script:
    """Says the prepared things one after the other. A text is an answer, a Call is the wish to use a tool, a function gets the messages."""

    def __init__(self, *lines):
        self.lines, self.seen = list(lines), []

    def __call__(self, messages, tools=()):
        self.seen.append(list(messages))
        if not self.lines:
            raise ModelError("the script is over")
        x = self.lines.pop(0)
        x = x(messages) if callable(x) else x
        if isinstance(x, Exception):
            raise x
        if isinstance(x, Message):
            return x
        calls = [x] if isinstance(x, Call) else x if isinstance(x, list) else []
        return Message("assistant", "" if calls else x, calls)


class Ollama:
    """Free and on your own computer: ollama pull qwen2.5:7b"""

    def __init__(self, model="qwen2.5:7b", url="http://localhost:11434", send=None):
        self.model, self.url, self.send = model, url, send or self.post

    def post(self, body):
        q = urllib.request.Request(self.url + "/api/chat", json.dumps(body).encode(), {"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(q, timeout=300) as r:
                return json.load(r)
        except (urllib.error.URLError, TimeoutError) as e:
            raise ModelError(f"Ollama does not answer at {self.url}: {e}") from e

    def __call__(self, messages, tools=()):
        out = []
        for m in messages:
            x = {"role": m.role, "content": m.text}
            if m.calls:
                x["tool_calls"] = [{"function": {"name": c.tool, "arguments": c.args}} for c in m.calls]
            if m.tool:
                x["tool_name"] = m.tool
            out.append(x)
        got = self.send({"model": self.model, "messages": out, "tools": list(tools), "stream": False, "options": {"temperature": 0}})["message"]
        calls = [Call(c["function"]["name"], c["function"].get("arguments") or {}) for c in got.get("tool_calls") or []]
        return Message("assistant", got.get("content") or "", calls)


def calls_in(text, names):
    """Find {"name": ..., "arguments": {...}} anywhere in a text. Returns (calls, the text without them)."""
    out, rest, at, read = [], [], 0, json.JSONDecoder()
    for m in re.finditer(r"\{", text):
        if m.start() < at:
            continue
        try:
            x, end = read.raw_decode(text, m.start())
        except ValueError:
            continue
        name = isinstance(x, dict) and (x.get("name") or x.get("tool"))
        if name in names:
            args = x.get("arguments", x.get("parameters", x.get("args", {})))
            out.append(Call(name, json.loads(args) if isinstance(args, str) else args or {}))
            rest.append(text[at:m.start()])
            at = end
    rest = "".join(rest) + text[at:]
    return out, re.sub(r"</?tool_call>|```(?:json)?\s*```", "", rest).strip()


class ReadsText:
    """Around any model: turns written tool calls into real ones."""

    def __init__(self, model):
        self.model = model

    def __call__(self, messages, tools=()):
        got = self.model(messages, tools)
        if not got.calls and got.text:
            got.calls, got.text = calls_in(got.text, {t["function"]["name"] for t in tools})
        return got


class Patient:
    """Around any model: waits and tries again, longer each time."""

    def __init__(self, model, times=3, wait=1., sleep=None):
        import time
        self.model, self.times, self.wait, self.sleep = model, times, wait, sleep or time.sleep

    def __call__(self, messages, tools=()):
        for n in range(self.times):
            try:
                return self.model(messages, tools)
            except ModelError:
                if n == self.times - 1:
                    raise
                self.sleep(self.wait * 2 ** n)
