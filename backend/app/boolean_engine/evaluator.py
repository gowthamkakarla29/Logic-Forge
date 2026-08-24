"""Safe evaluation of the internal expression tree."""
from __future__ import annotations
from typing import Mapping

from .exceptions import InvalidInputValue, MissingVariable
from .expression_tree import And, Const, Node, Not, Or, Var, collect_variables


def evaluate(node: Node, assignment: Mapping[str, int]) -> int:
    """Evaluate ``node`` under an assignment of strict integer 0/1 values."""
    required = collect_variables(node)
    missing = required - set(assignment.keys())
    if missing:
        raise MissingVariable(
            f"Assignment is missing value(s) for variable(s): {sorted(missing)}"
        )
    for name in required:
        value = assignment[name]
        # bool is a subclass of int; reject it to keep the public contract strict.
        if type(value) is not int or value not in (0, 1):
            raise InvalidInputValue(
                f"Variable '{name}' must be assigned integer 0 or 1, got {value!r}"
            )
    return _eval(node, assignment)


def _eval(node: Node, assignment: Mapping[str, int]) -> int:
    if isinstance(node, Const):
        return node.value
    if isinstance(node, Var):
        return assignment[node.name]
    if isinstance(node, Not):
        return 1 - _eval(node.operand, assignment)
    if isinstance(node, And):
        return 1 if all(_eval(c, assignment) for c in node.operands) else 0
    if isinstance(node, Or):
        return 1 if any(_eval(c, assignment) for c in node.operands) else 0
    raise TypeError(f"Unknown node type: {type(node)!r}")
