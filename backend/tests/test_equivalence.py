import itertools

import pytest

from app.boolean_engine import evaluate, from_maxterms, from_minterms, parse_expression, simplify_expression

EXPRESSIONS = [
    ("A", ["A"]),
    ("A'", ["A"]),
    ("AB", ["A", "B"]),
    ("A+B", ["A", "B"]),
    ("A'B+AC", ["A", "B", "C"]),
    ("AB+AB'", ["A", "B"]),
    ("A+AB", ["A", "B"]),
    ("A+A'", ["A"]),
    ("AA'", ["A"]),
    ("(A+B)(C+D)", ["A", "B", "C", "D"]),
    ("A'B+AC+BC", ["A", "B", "C"]),
    ("ABC + A'B'C'", ["A", "B", "C"]),
]


@pytest.mark.parametrize("expr_text,variables", EXPRESSIONS)
def test_original_vs_simplified_equivalent_for_every_row(expr_text, variables):
    original = parse_expression(expr_text, variables=variables)
    result = simplify_expression(original, variables)
    simplified = result["simplified_tree"]
    sop = result["sop_tree"]
    pos = result["pos_tree"]

    for combo in itertools.product((0, 1), repeat=len(variables)):
        assignment = dict(zip(variables, combo))
        expected = evaluate(original, assignment)
        assert evaluate(simplified, assignment) == expected, (
            f"simplified mismatch for {expr_text} @ {assignment}"
        )
        assert evaluate(sop, assignment) == expected, (
            f"SOP mismatch for {expr_text} @ {assignment}"
        )
        assert evaluate(pos, assignment) == expected, (
            f"POS mismatch for {expr_text} @ {assignment}"
        )


def test_minterm_and_expression_equivalence():
    # F(A,B,C) = Sm(1,3,5,7) should be logically equivalent to C
    # (F=1 exactly when C=1, for these particular minterms)
    from_terms = from_minterms(["A", "B", "C"], [1, 3, 5, 7])
    from_expr = parse_expression("C", variables=["A", "B", "C"])
    for combo in itertools.product((0, 1), repeat=3):
        assignment = dict(zip(["A", "B", "C"], combo))
        assert evaluate(from_terms, assignment) == evaluate(from_expr, assignment)


def test_maxterm_complement_of_minterm_equivalence():
    minterm_tree = from_minterms(["A", "B", "C"], [0, 1, 2, 3, 4, 5, 6])  # all but 7
    maxterm_tree = from_maxterms(["A", "B", "C"], [7])  # zero only at 7
    for combo in itertools.product((0, 1), repeat=3):
        assignment = dict(zip(["A", "B", "C"], combo))
        assert evaluate(minterm_tree, assignment) == evaluate(maxterm_tree, assignment)
