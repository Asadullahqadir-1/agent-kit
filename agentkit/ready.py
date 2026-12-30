"""Tools that many agents need."""
import ast
import datetime
import math
import operator
from pathlib import Path

from .tools import ToolError, tool

DO = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv, ast.FloorDiv: operator.floordiv, ast.Mod: operator.mod, ast.USub: operator.neg, ast.UAdd: operator.pos}
CALL = {"sqrt": math.sqrt, "round": round, "abs": abs, "min": min, "max": max}


def value(n):
    if isinstance(n, ast.Constant) and type(n.value) in (int, float):
        return n.value
    if isinstance(n, ast.BinOp) and isinstance(n.op, ast.Pow):
        a, b = value(n.left), value(n.right)
        if abs(b) > 100 or abs(a) > 1e6:
            raise ToolError("this power is too big")
        return a ** b
    if isinstance(n, ast.BinOp) and type(n.op) in DO:
        return DO[type(n.op)](value(n.left), value(n.right))
    if isinstance(n, ast.UnaryOp) and type(n.op) in DO:
        return DO[type(n.op)](value(n.operand))
    if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in CALL and not n.keywords:
        return CALL[n.func.id](*map(value, n.args))
    raise ToolError("only numbers, + - * / // % ** and sqrt, round, abs, min, max")


@tool
def calculate(formula: str):
    """Work out a formula, for example (3 + 4) * 2.5"""
    try:
        return value(ast.parse(formula.replace("^", "**").replace(",", "") if "(" not in formula else formula.replace("^", "**"), mode="eval").body)
    except ZeroDivisionError:
        raise ToolError("you cannot divide by zero") from None
    except (SyntaxError, ValueError, TypeError, OverflowError, RecursionError) as e:
        raise ToolError(f"I cannot read this formula: {e}") from None


class Folder:
    """Read and write in this folder and nowhere else. Writing needs a yes."""

    def __init__(self, root, most=200_000):
        self.root, self.most = Path(root).resolve(), most

    def at(self, name):
        p = (self.root / name).resolve()
        if p != self.root and self.root not in p.parents:
            raise ToolError("this path is outside the allowed folder")
        return p

    def tools(self):
        @tool
        def list_files(folder: str = "."):
            """Names of the files in a folder."""
            p = self.at(folder)
            if not p.is_dir():
                raise ToolError(f"there is no folder {folder!r}")
            return "\n".join(sorted(x.name + ("/" if x.is_dir() else "") for x in p.iterdir())) or "empty"

        @tool
        def read_file(name: str):
            """The text of a file."""
            p = self.at(name)
            if not p.is_file():
                raise ToolError(f"there is no file {name!r}")
            if p.stat().st_size > self.most:
                raise ToolError("this file is too big")
            return p.read_text(encoding="utf-8", errors="replace")

        @tool(risky=True)
        def write_file(name: str, text: str):
            """Write a file. An old file with this name is replaced."""
            p = self.at(name)
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text, encoding="utf-8")
            return f"{len(text)} letters written to {name}"
        return [list_files, read_file, write_file]


@tool
def days_between(first: str, second: str):
    """How many days lie between two dates, written like 2026-12-31."""
    try:
        a, b = (datetime.date.fromisoformat(x) for x in (first, second))
    except ValueError:
        raise ToolError("write dates like 2026-12-31") from None
    return f"{(b - a).days} days. {first} is a {a:%A}, {second} is a {b:%A}."


def today(now=datetime.date.today):
    @tool
    def current_date():
        """The date of today."""
        return f"{now():%A, %Y-%m-%d}"
    return current_date
