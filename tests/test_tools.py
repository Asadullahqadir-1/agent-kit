from typing import Literal

from agentkit.tools import tool


@tool
def weather(city: str, days: int = 1, unit: Literal["C", "F"] = "C"):
    """The weather of a city.

    city: Name of the city, in English
    """
    return f"{city} {days} {unit}"


def test_schema_from_hints():
    assert weather.name == "weather" and weather.what == "The weather of a city."
    assert weather.schema["required"] == ["city"]
    assert weather.schema["properties"]["city"] == {"type": "string", "description": "Name of the city, in English"}
    assert weather.schema["properties"]["unit"] == {"type": "string", "enum": ["C", "F"]}


def test_lists_and_optional():
    @tool
    def f(a: list[int], b: str | None = None):
        """x"""
    assert f.schema["properties"] == {"a": {"type": "array", "items": {"type": "integer"}}, "b": {"type": "string"}}
