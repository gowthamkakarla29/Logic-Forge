import itertools

import pytest

from app.boolean_engine import evaluate, parse_expression, simplify_expression


def _all_rows_equal(tree_a, tree_b, variables):
    for combo in itertools.product((0, 1), repeat=len(variables)):
        assignment = dict(zip(variables, combo))
        if evaluate(tree_a, assignment) != evaluate(tree_b, assignment):
            return False
    return True


def test_absorption_ab_plus_a_not_b():
    # AB + AB' = A
    tree = parse_expression("AB+AB'", variables=["A", "B"])
    result = simplify_expression(tree, ["A", "B"])
    assert _all_rows_equal(tree, result["simplified_tree"], ["A", "B"])
    assert result["simplified"] == "A"


def test_absorption_a_plus_ab():
    # A + AB = A
    tree = parse_expression("A+AB", variables=["A", "B"])
    result = simplify_expression(tree, ["A", "B"])
    assert _all_rows_equal(tree, result["simplified_tree"], ["A", "B"])
    assert result["simplified"] == "A"


def test_complement_law_or():
    # A + A' = 1
    tree = parse_expression("A+A'", variables=["A"])
    result = simplify_expression(tree, ["A"])
    assert result["simplified"] == "1"
    assert _all_rows_equal(tree, result["simplified_tree"], ["A"])


def test_complement_law_and():
    # A A' = 0
    tree = parse_expression("AA'", variables=["A"])
    result = simplify_expression(tree, ["A"])
    assert result["simplified"] == "0"
    assert _all_rows_equal(tree, result["simplified_tree"], ["A"])


def test_idempotent_or():
    # A + A = A
    tree = parse_expression("A+A", variables=["A"])
    result = simplify_expression(tree, ["A"])
    assert result["simplified"] == "A"


def test_significant_simplification_example():
    # F = A'B + AC + BC  ->  BC is redundant (consensus theorem):
    # simplifies to A'B + AC
    tree = parse_expression("A'B+AC+BC", variables=["A", "B", "C"])
    result = simplify_expression(tree, ["A", "B", "C"])
    assert _all_rows_equal(tree, result["simplified_tree"], ["A", "B", "C"])
    # the simplified form must be strictly shorter than the original
    assert len(result["simplified"]) < len("A'B+AC+BC")


def test_sop_and_pos_are_both_equivalent_to_original():
    tree = parse_expression("A'B+AC", variables=["A", "B", "C"])
    result = simplify_expression(tree, ["A", "B", "C"])
    assert _all_rows_equal(tree, result["sop_tree"], ["A", "B", "C"])
    assert _all_rows_equal(tree, result["pos_tree"], ["A", "B", "C"])


def test_single_variable_simplifies_to_itself():
    tree = parse_expression("A", variables=["A"])
    result = simplify_expression(tree, ["A"])
    assert result["simplified"] == "A"


def test_double_complement_simplifies():
    tree = parse_expression("A''", variables=["A"])
    result = simplify_expression(tree, ["A"])
    assert result["simplified"] == "A"
