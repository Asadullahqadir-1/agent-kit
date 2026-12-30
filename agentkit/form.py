"""Get data instead of a text: the answer must fit a dataclass."""
import dataclasses
import json
import re
import typing

from .tools import ToolError, fit, shape
from .types import Message


def schema(cls):
    hints = typing.get_type_hints(cls)
    return {f.name: shape(hints[f.name]) for f in dataclasses.fields(cls)}


def read(text, cls):
    m = re.search(r"\{.*\}", text, re.S)
    if not m:
        raise ToolError("there is no JSON object in the answer")
    try:
        data = json.loads(m.group())
    except ValueError as e:
        raise ToolError(f"the JSON is broken: {e}") from None
    s = schema(cls)
    need = [f.name for f in dataclasses.fields(cls) if f.default is dataclasses.MISSING and f.default_factory is dataclasses.MISSING]
    missing = [n for n in need if data.get(n) is None]
    if missing:
        raise ToolError(f"missing: {', '.join(missing)}")
    return cls(**{k: fit(data[k], s[k], k) for k in s if data.get(k) is not None})


def fill(model, question, cls, tries=3):
    """Ask, check, and send the mistake back until it fits."""
    messages = [Message("user", f"{question}\n\nAnswer only with a JSON object of this form:\n{json.dumps(schema(cls))}")]
    for n in range(tries):
        said = model(messages)
        try:
            return read(said.text, cls)
        except ToolError as e:
            if n == tries - 1:
                raise
            messages += [said, Message("user", f"That does not fit: {e}. Send the whole JSON again.")]
