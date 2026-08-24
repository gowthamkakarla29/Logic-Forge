from __future__ import annotations

from app.boolean_engine.expression_tree import And, Const, Node, Not, Or, Var
from .model import CircuitGraph, GraphBuilder


def _is_literal(node: Node) -> bool:
    return isinstance(node, Var) or (
        isinstance(node, Not) and isinstance(node.operand, Var)
    )


def _literal_signal(b: GraphBuilder, literal: Node, gate: str) -> str:
    """Return a signal equal to the literal, using only the universal gate."""
    if isinstance(literal, Var):
        return b.input(literal.name)
    if isinstance(literal, Not) and isinstance(literal.operand, Var):
        x = b.input(literal.operand.name)
        return b.gate(gate, [x, x])
    raise ValueError("Expected a literal")


def _constant_universal(b: GraphBuilder, value: int, gate: str, variables: list[str]) -> str:
    """Realize 0/1 with only NAND or only NOR when an input variable exists."""
    if not variables:
        return b.node("CONST", str(value), value)
    x = b.input(variables[0])
    nx = b.gate(gate, [x, x])
    if gate == "NAND":
        one = b.gate("NAND", [x, nx])       # ~(x & ~x) = 1
        return one if value == 1 else b.gate("NAND", [one, one])
    zero = b.gate("NOR", [x, nx])           # ~(x | ~x) = 0
    return zero if value == 0 else b.gate("NOR", [zero, zero])


def build_nand_circuit(sop_tree: Node, variables: list[str]) -> CircuitGraph:
    """Build a NAND-only circuit directly from simplified SOP/DNF."""
    b = GraphBuilder()

    if isinstance(sop_tree, Const):
        signal = _constant_universal(b, sop_tree.value, "NAND", variables)
        b.output(signal)
        return b.graph

    terms = list(sop_tree.operands) if isinstance(sop_tree, Or) else [sop_tree]

    def term_complement(term: Node) -> str:
        # Return ~term.
        if isinstance(term, Var):
            x = b.input(term.name)
            return b.gate("NAND", [x, x])
        if isinstance(term, Not) and isinstance(term.operand, Var):
            # ~(~x) = x
            return b.input(term.operand.name)
        if isinstance(term, And):
            if not all(_is_literal(c) for c in term.operands):
                raise ValueError("SOP product term contains non-literal operand")
            signals = [_literal_signal(b, c, "NAND") for c in term.operands]
            return b.gate("NAND", signals)
        raise ValueError("Input is not valid SOP/DNF")

    if len(terms) == 1:
        comp = term_complement(terms[0])
        signal = b.gate("NAND", [comp, comp])
    else:
        complements = [term_complement(t) for t in terms]
        signal = b.gate("NAND", complements)
    b.output(signal)
    return b.graph


def build_nor_circuit(pos_tree: Node, variables: list[str]) -> CircuitGraph:
    """Build a NOR-only circuit directly from simplified POS/CNF."""
    b = GraphBuilder()

    if isinstance(pos_tree, Const):
        signal = _constant_universal(b, pos_tree.value, "NOR", variables)
        b.output(signal)
        return b.graph

    clauses = list(pos_tree.operands) if isinstance(pos_tree, And) else [pos_tree]

    def clause_complement(clause: Node) -> str:
        # Return ~clause.
        if isinstance(clause, Var):
            x = b.input(clause.name)
            return b.gate("NOR", [x, x])
        if isinstance(clause, Not) and isinstance(clause.operand, Var):
            return b.input(clause.operand.name)  # ~(~x) = x
        if isinstance(clause, Or):
            if not all(_is_literal(c) for c in clause.operands):
                raise ValueError("POS sum clause contains non-literal operand")
            signals = [_literal_signal(b, c, "NOR") for c in clause.operands]
            return b.gate("NOR", signals)
        raise ValueError("Input is not valid POS/CNF")

    if len(clauses) == 1:
        comp = clause_complement(clauses[0])
        signal = b.gate("NOR", [comp, comp])
    else:
        complements = [clause_complement(c) for c in clauses]
        signal = b.gate("NOR", complements)
    b.output(signal)
    return b.graph
