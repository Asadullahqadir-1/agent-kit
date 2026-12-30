"""What is passed around."""
from dataclasses import dataclass, field


@dataclass
class Call:
    """The model wants to use a tool."""
    tool: str
    args: dict = field(default_factory=dict)


@dataclass
class Message:
    role: str                 # system, user, assistant, tool
    text: str = ""
    calls: list = field(default_factory=list)
    tool: str = ""

    def short(self, n=80):
        return self.text if len(self.text) <= n else self.text[: n - 1] + "…"
