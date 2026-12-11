"""Bounded arithmetic expression evaluator; never executes Python code."""
from __future__ import annotations
import ast
import math
import operator

MAX_SOURCE_CHARS = 256
MAX_AST_NODES = 64
MAX_ABS_RESULT = 1_000_000_000_000.0
_ALLOWED = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv}


def evaluate(source: str) -> float:
    if not isinstance(source, str) or not source.strip():
        raise ValueError("expression is required")
    if len(source) > MAX_SOURCE_CHARS:
        raise ValueError("expression too long")
    try:
        tree = ast.parse(source, mode="eval")
    except (SyntaxError, ValueError, MemoryError) as exc:
        raise ValueError("invalid expression") from exc
    if sum(1 for _ in ast.walk(tree)) > MAX_AST_NODES:
        raise ValueError("expression is too complex")

    def checked(value: float) -> float:
        result = float(value)
        if not math.isfinite(result) or abs(result) > MAX_ABS_RESULT:
            raise ValueError("expression result outside supported numeric range")
        return result

    def visit(node: ast.AST) -> float:
        if isinstance(node, ast.Expression):
            return visit(node.body)
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return checked(node.value)
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
            value = visit(node.operand)
            return checked(value if isinstance(node.op, ast.UAdd) else -value)
        if isinstance(node, ast.BinOp) and type(node.op) in _ALLOWED:
            left, right = visit(node.left), visit(node.right)
            if isinstance(node.op, ast.Div) and right == 0:
                raise ValueError("division by zero")
            try:
                return checked(_ALLOWED[type(node.op)](left, right))
            except (OverflowError, ZeroDivisionError) as exc:
                raise ValueError("invalid arithmetic result") from exc
        raise ValueError("unsupported expression")

    return visit(tree)
