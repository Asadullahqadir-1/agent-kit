"""Tools are normal functions. Their type hints and their text tell the model how to use them."""
import inspect
import re
import types
import typing
from dataclasses import dataclass


class ToolError(Exception):
    """The model made a mistake that it can repair: the text goes back to it."""


NAMES = {str: "string", int: "integer", float: "number", bool: "boolean", list: "array", dict: "object"}


def shape(hint):
    """A type hint as JSON schema."""
    base, args = typing.get_origin(hint), typing.get_args(hint)
    if base in (typing.Union, types.UnionType):
        return shape(next(a for a in args if a is not type(None)))
    if base is typing.Literal:
        return {"type": NAMES[type(args[0])], "enum": list(args)}
    if base is list:
        return {"type": "array", "items": shape(args[0])}
    return {"type": NAMES.get(base or hint, "string")}


@dataclass
class Tool:
    name: str
    what: str
    schema: dict
    run: object
    risky: bool = False


def tool(f=None, *, risky=False):
    """Use it as @tool or as @tool(risky=True). Risky tools ask a person first."""
    if f is None:
        return lambda g: tool(g, risky=risky)
    hints, doc = typing.get_type_hints(f), inspect.getdoc(f) or ""
    fields, need = {}, []
    for name, p in inspect.signature(f).parameters.items():
        fields[name] = shape(hints.get(name, str))
        about = re.search(rf"^{name}:\s*(.+)$", doc, re.M)
        if about:
            fields[name]["description"] = about.group(1)
        if p.default is inspect.Parameter.empty:
            need.append(name)
    return Tool(f.__name__, doc.split("\n")[0], {"type": "object", "properties": fields, "required": need}, f, risky)


def fit(value, s, name):
    """The value in the right type, or an error the model can understand. Models often send numbers as text."""
    kind = s["type"]
    try:
        if kind == "integer" and not isinstance(value, bool) and float(value) == int(float(value)):
            value = int(float(value))
        elif kind == "number" and not isinstance(value, bool):
            value = float(value)
        elif kind == "boolean" and isinstance(value, str) and value.lower() in ("true", "false"):
            value = value.lower() == "true"
    except (TypeError, ValueError, OverflowError):
        pass
    good = {"string": str, "integer": int, "number": float, "boolean": bool, "array": list, "object": dict}[kind]
    if not isinstance(value, good) or kind == "integer" and isinstance(value, bool):
        raise ToolError(f"{name} must be {kind}, not {value!r}")
    if "enum" in s and value not in s["enum"]:
        raise ToolError(f"{name} must be one of {', '.join(map(str, s['enum']))}, not {value!r}")
    return [fit(v, s["items"], f"{name}[{i}]") for i, v in enumerate(value)] if kind == "array" and "items" in s else value


def check(t, args):
    if not isinstance(args, dict):
        raise ToolError("the arguments must be an object with names")
    known, extra = t.schema["properties"], [a for a in args if a not in t.schema["properties"]]
    if extra:
        raise ToolError(f"{t.name} does not know {extra[0]!r}. It knows: {', '.join(known) or 'nothing'}")
    missing = [n for n in t.schema["required"] if args.get(n) is None]
    if missing:
        raise ToolError(f"{t.name} needs {', '.join(missing)}")
    return {k: fit(v, known[k], k) for k, v in args.items() if v is not None}


class Toolbox:
    def __init__(self, tools=()):
        self.tools = {}
        for t in tools:
            self.add(t)

    def add(self, t):
        t = t if isinstance(t, Tool) else tool(t)
        if t.name in self.tools:
            raise ValueError(f"there are two tools with the name {t.name}")
        self.tools[t.name] = t
        return t

    def get(self, name):
        if name not in self.tools:
            raise ToolError(f"there is no tool {name!r}. There are: {', '.join(self.tools) or 'none'}")
        return self.tools[name]

    def only(self, *names):
        return Toolbox(self.get(n) for n in names)

    def describe(self):
        return [{"type": "function", "function": {"name": t.name, "description": t.what, "parameters": t.schema}} for t in self.tools.values()]
