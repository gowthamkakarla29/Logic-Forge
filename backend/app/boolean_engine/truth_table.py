"""
Truth-table generation.

Generates the complete 2**n row truth table for a given variable list, and
independently evaluates BOTH the original and simplified expression trees
against every row (never assuming they match — see Phase 0 architecture
section 7 on why verification always re-derives rather than trusts).
"""

from __future__ import annotations

import itertools
from typing import List, Optional, Sequence, TypedDict

from .evaluator import evaluate
from .exceptions import TooManyVariables
from .expression_tree import Node
from .config import MAX_VARIABLES


class TruthTableRow(TypedDict):
    inputs: dict
    original: int
    simplified: Optional[int]


def generate_truth_table(
    variables: Sequence[str],
    original: Node,
    simplified: Optional[Node] = None,
) -> List[TruthTableRow]:
    """Generate the full truth table for `variables`.

    Row ordering is deterministic: the first variable in `variables` is the
    most-significant bit, so for variables=["A","B","C"] rows are produced
    in the order 000, 001, 010, 011, 100, 101, 110, 111.
    """
    if len(variables) > MAX_VARIABLES:
        raise TooManyVariables(
            f"Maximum {MAX_VARIABLES} variables supported, got {len(variables)}"
        )

    rows: List[TruthTableRow] = []
    for combo in itertools.product((0, 1), repeat=len(variables)):
        assignment = dict(zip(variables, combo))
        row: TruthTableRow = {
            "inputs": assignment,
            "original": evaluate(original, assignment),
            "simplified": evaluate(simplified, assignment) if simplified is not None else None,
        }
        rows.append(row)
    return rows
