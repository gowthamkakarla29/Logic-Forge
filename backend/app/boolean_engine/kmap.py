"""Karnaugh-map projection and implicant grouping for up to six variables."""
from __future__ import annotations

from dataclasses import dataclass
from itertools import product

from .evaluator import evaluate
from .expression_tree import And, Const, Node, Not, Or, Var, to_string

GRAY = {
    0: [""],
    1: ["0", "1"],
    2: ["00", "01", "11", "10"],
    3: ["000", "001", "011", "010", "110", "111", "101", "100"],
}


def _term_literals(term: Node) -> dict[str, int] | None:
    if isinstance(term, Const):
        return {} if term.value == 1 else None
    if isinstance(term, Var):
        return {term.name: 1}
    if isinstance(term, Not) and isinstance(term.operand, Var):
        return {term.operand.name: 0}
    if isinstance(term, And):
        out: dict[str, int] = {}
        for child in term.operands:
            lit = _term_literals(child)
            if lit is None:
                return None
            out.update(lit)
        return out
    return None


def _sop_terms(node: Node) -> list[Node]:
    if isinstance(node, Or):
        return list(node.operands)
    if isinstance(node, Const) and node.value == 0:
        return []
    return [node]


def build_kmap(variables: list[str], original: Node, sop_tree: Node, dont_cares: set[int] | None = None) -> dict | None:
    """Return a UI-ready Gray-code K-map for 1..6 variables, otherwise None."""
    dont_cares = dont_cares or set()
    n = len(variables)
    if n < 1 or n > 6:
        return None

    row_vars = variables[: n // 2]
    col_vars = variables[n // 2 :]
    row_codes = GRAY[len(row_vars)]
    col_codes = GRAY[len(col_vars)]

    cells = []
    coord_by_index: dict[int, tuple[int, int]] = {}
    for r, rb in enumerate(row_codes):
        for c, cb in enumerate(col_codes):
            bits = rb + cb
            assignment = {name: int(bits[i]) for i, name in enumerate(variables)}
            idx = int(bits or "0", 2)
            value = "x" if idx in dont_cares else evaluate(original, assignment)
            cells.append({"row": r, "col": c, "index": idx, "value": value, "bits": bits})
            coord_by_index[idx] = (r, c)

    groups = []
    for gi, term in enumerate(_sop_terms(sop_tree)):
        literals = _term_literals(term)
        if literals is None:
            continue
        covered = []
        for bits in product([0, 1], repeat=n):
            assignment = dict(zip(variables, bits))
            if all(assignment[name] == val for name, val in literals.items()):
                idx = int("".join(map(str, bits)), 2)
                if idx in dont_cares or evaluate(original, assignment) == 1:
                    r, c = coord_by_index[idx]
                    covered.append({"index": idx, "row": r, "col": c})
        if covered:
            groups.append({
                "id": f"g{gi+1}",
                "term": to_string(term),
                "cells": covered,
                "size": len(covered),
            })

    return {
        "supported": True,
        "variables": variables,
        "row_variables": row_vars,
        "column_variables": col_vars,
        "row_codes": row_codes,
        "column_codes": col_codes,
        "cells": cells,
        "groups": groups,
        "simplified_expression": to_string(sop_tree),
        "note": "Groups correspond to the minimized SOP implicants used by the deterministic backend. For 5–6 variables the map expands to 4×8 or 8×8 Gray-code cells.",
    }
