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
