"""
Internal Boolean expression AST.

This is the stable, framework-agnostic representation that every other
module (simplify, truth_table, evaluator, and — in Phase 2 — circuit
generation) builds on. It intentionally knows nothing about SymPy's
internal representation; SymPy is used only as an implementation detail of
`simplify.py`, and this module provides the two conversion functions
(`to_sympy` / `from_sympy`) that isolate the rest of the codebase from it.

Per the Phase 1 spec, the AST is deliberately limited to four node types:
Var, Not, And, Or (plus Const for the 0/1 constant functions that fall out
of degenerate minterm/maxterm/truth-table input). XOR is NOT supported.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Tuple, Union

import sympy
from sympy.logic.boolalg import And as SAnd
from sympy.logic.boolalg import BooleanFalse, BooleanTrue
from sympy.logic.boolalg import Not as SNot
from sympy.logic.boolalg import Or as SOr


# ---------------------------------------------------------------------------
# AST node types
# ---------------------------------------------------------------------------

class Node:
    """Marker base class for all AST nodes."""


@dataclass(frozen=True)
class Const(Node):
    """A constant 0 or 1. Only ever appears for degenerate functions
    (e.g. F = 0, F = 1) that arise from minterm/maxterm/truth-table input,
    or as the result of simplifying a tautology/contradiction."""

    value: int  # 0 or 1

    def __post_init__(self) -> None:
        if self.value not in (0, 1):
            raise ValueError("Const value must be 0 or 1")


@dataclass(frozen=True)
class Var(Node):
    """A single Boolean variable, referenced by name."""

    name: str


@dataclass(frozen=True)
class Not(Node):
    """Logical negation of a single operand."""

    operand: Node


@dataclass(frozen=True)
class And(Node):
    """N-ary logical AND. Operands are stored as a tuple (not nested binary
    And nodes) so that e.g. `A AND B AND C` is one And node with three
    operands, not And(And(A, B), C) — this keeps expression trees flatter
    and circuit diagrams (Phase 2) closer to how a human would draw them."""

    operands: Tuple[Node, ...]

    def __post_init__(self) -> None:
        if len(self.operands) < 2:
            raise ValueError("And requires at least 2 operands")


@dataclass(frozen=True)
class Or(Node):
    """N-ary logical OR. See And for why operands are flattened."""

    operands: Tuple[Node, ...]

    def __post_init__(self) -> None:
        if len(self.operands) < 2:
            raise ValueError("Or requires at least 2 operands")


BoolNode = Union[Const, Var, Not, And, Or]


# ---------------------------------------------------------------------------
# Flattening constructors
# ---------------------------------------------------------------------------

def make_and(*nodes: Node) -> Node:
    """Build an And node, flattening any nested And operands and collapsing
    to a bare node when only one operand results."""
    flat = []
    for n in nodes:
        if isinstance(n, And):
            flat.extend(n.operands)
        else:
            flat.append(n)
    if len(flat) == 1:
        return flat[0]
    return And(tuple(flat))


def make_or(*nodes: Node) -> Node:
    """Build an Or node, flattening any nested Or operands and collapsing
    to a bare node when only one operand results."""
    flat = []
    for n in nodes:
        if isinstance(n, Or):
            flat.extend(n.operands)
        else:
            flat.append(n)
    if len(flat) == 1:
        return flat[0]
    return Or(tuple(flat))


# ---------------------------------------------------------------------------
# Variable collection
# ---------------------------------------------------------------------------

def collect_variables(node: Node, _acc: set | None = None) -> set:
    """Return the set of variable names referenced anywhere in the tree."""
    acc = set() if _acc is None else _acc
    if isinstance(node, Var):
        acc.add(node.name)
    elif isinstance(node, Not):
        collect_variables(node.operand, acc)
    elif isinstance(node, (And, Or)):
        for child in node.operands:
            collect_variables(child, acc)
    elif isinstance(node, Const):
        pass
    else:  # pragma: no cover - defensive
        raise TypeError(f"Unknown node type: {type(node)!r}")
    return acc


# ---------------------------------------------------------------------------
# SymPy interop
# ---------------------------------------------------------------------------

def to_sympy(node: Node, symbol_map: dict[str, sympy.Symbol]):
    """Convert an internal tree into a SymPy Boolean expression."""
    if isinstance(node, Const):
        return sympy.true if node.value == 1 else sympy.false
    if isinstance(node, Var):
        try:
            return symbol_map[node.name]
        except KeyError as exc:
            raise KeyError(
                f"Variable '{node.name}' not present in symbol_map"
            ) from exc
    if isinstance(node, Not):
        return SNot(to_sympy(node.operand, symbol_map))
    if isinstance(node, And):
        return SAnd(*[to_sympy(c, symbol_map) for c in node.operands])
    if isinstance(node, Or):
        return SOr(*[to_sympy(c, symbol_map) for c in node.operands])
    raise TypeError(f"Unknown node type: {type(node)!r}")  # pragma: no cover


def from_sympy(expr) -> Node:
    """Convert a SymPy Boolean expression back into an internal tree."""
    if isinstance(expr, BooleanTrue):
        return Const(1)
    if isinstance(expr, BooleanFalse):
        return Const(0)
    if isinstance(expr, sympy.Symbol):
        return Var(expr.name)
    if isinstance(expr, SNot):
        return Not(from_sympy(expr.args[0]))
    if isinstance(expr, SAnd):
        return make_and(*[from_sympy(a) for a in expr.args])
    if isinstance(expr, SOr):
        return make_or(*[from_sympy(a) for a in expr.args])
    raise TypeError(f"Unsupported SymPy expression type: {type(expr)!r}")


# ---------------------------------------------------------------------------
# Stringification
# ---------------------------------------------------------------------------

def _precedence(node: Node) -> int:
    """Higher binds tighter. OR=1, AND=2, NOT=3, atoms=4."""
    if isinstance(node, Or):
        return 1
    if isinstance(node, And):
        return 2
    if isinstance(node, Not):
        return 3
    return 4  # Var / Const


def to_string(node: Node) -> str:
    """Render the tree back into the conventional notation used throughout
    the project: `'` for NOT, juxtaposition for AND, `+` for OR, with
    parentheses inserted only where precedence requires them."""
    return _render(node, min_prec=0)


def _render(node: Node, min_prec: int) -> str:
    if isinstance(node, Const):
        text, prec = ("1" if node.value == 1 else "0"), 4
    elif isinstance(node, Var):
        text, prec = node.name, 4
    elif isinstance(node, Not):
        operand = node.operand
        if isinstance(operand, (Var, Const)):
            text = _render(operand, 0) + "'"
        else:
            text = "(" + _render(operand, 0) + ")'"
        prec = 3
    elif isinstance(node, And):
        text = "".join(_render(child, 3) for child in node.operands)
        prec = 2
    elif isinstance(node, Or):
        text = " + ".join(_render(child, 2) for child in node.operands)
        prec = 1
    else:  # pragma: no cover - defensive
        raise TypeError(f"Unknown node type: {type(node)!r}")

    if prec < min_prec:
        return "(" + text + ")"
    return text
