import itertools
import pytest

from app.boolean_engine import parse_expression, simplify_expression, evaluate
from app.circuit import (
    CircuitEdge, CircuitGraph, CircuitNode,
    build_basic_circuit, build_nand_circuit, build_nor_circuit,
    evaluate_circuit, verify_all,
)

CASES = [
    ("A", ["A"]),
    ("A'", ["A"]),
    ("A+B", ["A", "B"]),
    ("AB", ["A", "B"]),
    ("AB+C", ["A", "B", "C"]),
    ("A'B+AC", ["A", "B", "C"]),
    ("AB+AB'", ["A", "B"]),
    ("A+A'", ["A"]),
    ("AA'", ["A"]),
    ("(A+B)(C+D)", ["A", "B", "C", "D"]),
    ("A'B+AC+BC", ["A", "B", "C"]),
    ("ABC+A'B'C'", ["A", "B", "C"]),
]


def make_all(expr, variables):
    original = parse_expression(expr, variables=variables)
    simp = simplify_expression(original, variables)
    basic = build_basic_circuit(simp["simplified_tree"])
    nand = build_nand_circuit(simp["sop_tree"], variables)
    nor = build_nor_circuit(simp["pos_tree"], variables)
    return original, simp, basic, nand, nor


@pytest.mark.parametrize("expr,variables", CASES)
def test_all_circuits_equivalent_exhaustively(expr, variables):
    original, simp, basic, nand, nor = make_all(expr, variables)
    verification = verify_all(original, simp["simplified_tree"], basic, nand, nor, variables)
    assert verification["all_equivalent"], verification["mismatches"]


@pytest.mark.parametrize("expr,variables", CASES)
def test_nand_graph_has_only_nand_logic(expr, variables):
    _, _, _, nand, _ = make_all(expr, variables)
    assert {n.type for n in nand.nodes} <= {"INPUT", "NAND", "OUTPUT"}


@pytest.mark.parametrize("expr,variables", CASES)
def test_nor_graph_has_only_nor_logic(expr, variables):
    _, _, _, _, nor = make_all(expr, variables)
    assert {n.type for n in nor.nodes} <= {"INPUT", "NOR", "OUTPUT"}


def test_basic_uses_only_basic_gates():
    _, _, basic, _, _ = make_all("A'B+AC", ["A", "B", "C"])
    assert {n.type for n in basic.nodes} <= {"INPUT", "CONST", "AND", "OR", "NOT", "OUTPUT"}


def test_input_nodes_are_deduplicated_in_basic_graph():
    _, _, basic, _, _ = make_all("AB+AC", ["A", "B", "C"])
    labels = [n.label for n in basic.nodes if n.type == "INPUT"]
    assert labels.count("A") == 1


def test_circuit_evaluator_rejects_cycle():
    graph = CircuitGraph(
        nodes=[CircuitNode("a", "NAND", "NAND"), CircuitNode("o", "OUTPUT", "F")],
        edges=[CircuitEdge("e1", "a", "a", 0), CircuitEdge("e2", "a", "o", 0)],
    )
    with pytest.raises(ValueError, match="cycle"):
        evaluate_circuit(graph, {})


def test_verifier_detects_deliberately_wrong_basic_graph():
    original = parse_expression("A", variables=["A"])
    simp = simplify_expression(original, ["A"])
    # Wrong basic graph computes NOT A.
    bad = CircuitGraph(
        nodes=[
            CircuitNode("i", "INPUT", "A"),
            CircuitNode("n", "NOT", "NOT"),
            CircuitNode("o", "OUTPUT", "F"),
        ],
        edges=[CircuitEdge("e1", "i", "n", 0), CircuitEdge("e2", "n", "o", 0)],
    )
    nand = build_nand_circuit(simp["sop_tree"], ["A"])
    nor = build_nor_circuit(simp["pos_tree"], ["A"])
    result = verify_all(original, simp["simplified_tree"], bad, nand, nor, ["A"])
    assert not result["all_equivalent"]
    assert not result["original_vs_basic"]
    assert result["mismatches"]


def test_example_graph_evaluates_known_function():
    original, simp, basic, nand, nor = make_all("A'B+AC", ["A", "B", "C"])
    for combo in itertools.product((0, 1), repeat=3):
        a = dict(zip(["A", "B", "C"], combo))
        expected = evaluate(original, a)
        assert evaluate_circuit(basic, a) == expected
        assert evaluate_circuit(nand, a) == expected
        assert evaluate_circuit(nor, a) == expected
