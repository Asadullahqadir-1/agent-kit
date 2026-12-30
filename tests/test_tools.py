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


def test_numbers_as_text_are_repaired():
    from agentkit.tools import check
    assert check(weather, {"city": "Gilgit", "days": "3"}) == {"city": "Gilgit", "days": 3}


def test_clear_errors():
    import pytest
    from agentkit.tools import ToolError, check
    for args, text in (({}, "needs city"), ({"town": "x"}, "does not know 'town'"), ({"city": 5}, "must be string"), ({"city": "x", "unit": "K"}, "one of C, F"), ({"city": "x", "days": "many"}, "integer"), ([], "object")):
        with pytest.raises(ToolError, match=text):
            check(weather, args)


def test_toolbox():
    import pytest
    from agentkit.tools import Toolbox, ToolError
    box = Toolbox([weather])
    assert box.describe()[0]["function"]["name"] == "weather" and list(box.only("weather").tools) == ["weather"]
    with pytest.raises(ValueError):
        box.add(weather)
    with pytest.raises(ToolError, match="There are: weather"):
        box.get("wether")
