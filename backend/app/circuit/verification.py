from __future__ import annotations
import itertools
from typing import Any

from app.boolean_engine.evaluator import evaluate
from app.boolean_engine.expression_tree import Node
from .evaluator import evaluate_circuit
from .model import CircuitGraph


def verify_all(
    original: Node,
    simplified: Node,
    basic: CircuitGraph,
    nand: CircuitGraph,
    nor: CircuitGraph,
    variables: list[str],
) -> dict[str, Any]:
    result: dict[str, Any] = {
        "original_vs_simplified": True,
        "original_vs_basic": True,
        "original_vs_nand": True,
        "original_vs_nor": True,
        "all_equivalent": True,
        "mismatches": [],
    }
    reps = {
        "simplified": lambda a: evaluate(simplified, a),
        "basic": lambda a: evaluate_circuit(basic, a),
        "nand": lambda a: evaluate_circuit(nand, a),
        "nor": lambda a: evaluate_circuit(nor, a),
    }
    key_map = {
        "simplified": "original_vs_simplified",
        "basic": "original_vs_basic",
        "nand": "original_vs_nand",
        "nor": "original_vs_nor",
    }
    for combo in itertools.product((0, 1), repeat=len(variables)):
        assignment = dict(zip(variables, combo))
        expected = evaluate(original, assignment)
        for name, fn in reps.items():
            actual = fn(assignment)
            if actual != expected:
                result[key_map[name]] = False
                result["mismatches"].append({
                    "representation": name,
                    "inputs": assignment.copy(),
                    "expected": expected,
                    "actual": actual,
                })
    result["all_equivalent"] = all(result[k] for k in key_map.values())
    return result
