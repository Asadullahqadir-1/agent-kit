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
