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
