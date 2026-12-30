from dataclasses import dataclass

import pytest

from agentkit.form import fill
from agentkit.models import Script
from agentkit.tools import ToolError


@dataclass
class Trip:
    city: str
    days: int
    notes: str = ""


def test_mistakes_are_sent_back():
    m = Script("Sure!", '{"city": "Hunza"}', '```json\n{"city": "Hunza", "days": "4"}\n```')
    assert fill(m, "Plan", Trip) == Trip("Hunza", 4)
    assert "missing: days" in m.seen[2][-1].text


def test_gives_up():
    with pytest.raises(ToolError):
        fill(Script("a", "b"), "x", Trip, tries=2)
