from __future__ import annotations

from app.boolean_engine.expression_tree import And, Const, Node, Not, Or, Var
from .model import CircuitGraph, GraphBuilder


def build_basic_circuit(tree: Node) -> CircuitGraph:
    """Compile a (normally simplified) AST to AND/OR/NOT circuit graph."""
    b = GraphBuilder()

    def walk(node: Node) -> str:
        if isinstance(node, Var):
            return b.input(node.name)
        if isinstance(node, Const):
            return b.node("CONST", str(node.value), node.value)
        if isinstance(node, Not):
            return b.gate("NOT", [walk(node.operand)])
        if isinstance(node, And):
            return b.gate("AND", [walk(c) for c in node.operands])
        if isinstance(node, Or):
            return b.gate("OR", [walk(c) for c in node.operands])
        raise TypeError(f"Unsupported AST node: {type(node)!r}")

    b.output(walk(tree))
    return b.graph
