"""
Boolean simplification.

Wraps SymPy's `simplify_logic` to produce three results from one input
tree: a generic simplified form (SymPy picks whichever of SOP/POS is
shorter), a canonical SOP (sum-of-products / DNF) form, and a canonical POS
(product-of-sums / CNF) form.

Returns structured data (trees + strings), not just strings, since Phase 2
circuit generation needs the SOP tree (for NAND conversion) and the POS
tree (for NOR conversion) directly — see Phase 0 architecture, sections 5-6.
"""

from __future__ import annotations

from typing import Sequence, TypedDict

import sympy
from sympy.logic.boolalg import simplify_logic

from .expression_tree import Node, from_sympy, to_string, to_sympy


class SimplificationResult(TypedDict):
    simplified_tree: Node
    simplified: str
    sop_tree: Node
    sop: str
    pos_tree: Node
    pos: str


def simplify_expression(tree: Node, variables: Sequence[str]) -> SimplificationResult:
    """Simplify `tree` and return the generic/SOP/POS forms.

    `variables` fixes a stable symbol set (and thus stable evaluation
    context) even if simplification happens to eliminate a variable
    entirely (e.g. A + A' = 1 no longer mentions A).
    """
    symbol_map = {v: sympy.Symbol(v) for v in variables}
    sym_expr = to_sympy(tree, symbol_map)

    simplified_sym = simplify_logic(sym_expr, form=None)
    sop_sym = simplify_logic(sym_expr, form="dnf")
    pos_sym = simplify_logic(sym_expr, form="cnf")

    simplified_tree = from_sympy(simplified_sym)
    sop_tree = from_sympy(sop_sym)
    pos_tree = from_sympy(pos_sym)

    return {
        "simplified_tree": simplified_tree,
        "simplified": to_string(simplified_tree),
        "sop_tree": sop_tree,
        "sop": to_string(sop_tree),
        "pos_tree": pos_tree,
        "pos": to_string(pos_tree),
    }
