import pytest

from app.boolean_engine import (
    And,
    InvalidExpression,
    InvalidVariable,
    Not,
    Or,
    TooManyVariables,
    Var,
    evaluate,
    parse_expression,
    to_string,
)


def _truth(tree, **assignment):
    return evaluate(tree, assignment)


# ---------------------------------------------------------------------------
# Basic syntax forms
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "expr_text",
    ["A", "A'", "~A", "!A", "NOT A"],
)
def test_not_forms_agree(expr_text):
    tree = parse_expression(expr_text, variables=["A"])
    expected = 0 if expr_text != "A" else 1
    assert _truth(tree, A=1) == expected
    assert _truth(tree, A=0) == (1 - expected)


@pytest.mark.parametrize("expr_text", ["AB", "A&B", "A AND B"])
def test_and_forms_agree(expr_text):
    tree = parse_expression(expr_text, variables=["A", "B"])
    assert _truth(tree, A=1, B=1) == 1
    assert _truth(tree, A=1, B=0) == 0
    assert _truth(tree, A=0, B=1) == 0
    assert _truth(tree, A=0, B=0) == 0


def test_implicit_and_with_whitespace():
    tree = parse_expression("A B", variables=["A", "B"])
    assert _truth(tree, A=1, B=1) == 1
    assert _truth(tree, A=1, B=0) == 0


@pytest.mark.parametrize("expr_text", ["A+B", "A|B", "A OR B"])
def test_or_forms_agree(expr_text):
    tree = parse_expression(expr_text, variables=["A", "B"])
    assert _truth(tree, A=0, B=0) == 0
    assert _truth(tree, A=1, B=0) == 1
    assert _truth(tree, A=0, B=1) == 1
    assert _truth(tree, A=1, B=1) == 1


# ---------------------------------------------------------------------------
# Parentheses
# ---------------------------------------------------------------------------

def test_paren_or_then_and():
    # (A+B)C
    tree = parse_expression("(A+B)C", variables=["A", "B", "C"])
    assert _truth(tree, A=1, B=0, C=0) == 0
    assert _truth(tree, A=1, B=0, C=1) == 1
    assert _truth(tree, A=0, B=0, C=1) == 0


def test_and_then_paren_or():
    # A(B+C)
    tree = parse_expression("A(B+C)", variables=["A", "B", "C"])
    assert _truth(tree, A=1, B=1, C=0) == 1
    assert _truth(tree, A=0, B=1, C=1) == 0
    assert _truth(tree, A=1, B=0, C=0) == 0


def test_paren_and_paren():
    # (A+B)(C+D)
    tree = parse_expression("(A+B)(C+D)", variables=["A", "B", "C", "D"])
    assert _truth(tree, A=1, B=0, C=1, D=0) == 1
    assert _truth(tree, A=0, B=0, C=1, D=0) == 0
    assert _truth(tree, A=1, B=0, C=0, D=0) == 0


# ---------------------------------------------------------------------------
# Precedence: NOT > AND > OR
# ---------------------------------------------------------------------------

def test_precedence_or_binds_looser_than_implicit_and():
    # "A+B C" must mean A + (B AND C), not (A+B) AND C
    tree = parse_expression("A+B C", variables=["A", "B", "C"])
    assert isinstance(tree, Or)

    reference = parse_expression("A+(BC)", variables=["A", "B", "C"])
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                assert _truth(tree, A=a, B=b, C=c) == _truth(reference, A=a, B=b, C=c)

    # sanity: this is NOT the same as (A+B)C
    wrong = parse_expression("(A+B)C", variables=["A", "B", "C"])
    assert _truth(tree, A=1, B=0, C=0) != _truth(wrong, A=1, B=0, C=0)


def test_precedence_not_binds_tighter_than_and():
    # A'B means (A') AND B, not (AB)'
    tree = parse_expression("A'B", variables=["A", "B"])
    assert _truth(tree, A=0, B=1) == 1
    assert _truth(tree, A=1, B=1) == 0


def test_double_not_postfix():
    tree = parse_expression("A''", variables=["A"])
    assert _truth(tree, A=1) == 1
    assert _truth(tree, A=0) == 0


def test_mixed_prefix_and_postfix_not():
    tree = parse_expression("~A'", variables=["A"])
    # ~ applies to the whole factor A', i.e. ~(A') = A
    assert _truth(tree, A=1) == 1
    assert _truth(tree, A=0) == 0


# ---------------------------------------------------------------------------
# Errors
# ---------------------------------------------------------------------------

def test_empty_expression_raises():
    with pytest.raises(InvalidExpression):
        parse_expression("")


def test_unbalanced_parens_raises():
    with pytest.raises(InvalidExpression):
        parse_expression("(A+B", variables=["A", "B"])


def test_dangling_operator_raises():
    with pytest.raises(InvalidExpression):
        parse_expression("A+", variables=["A"])


def test_invalid_character_raises():
    with pytest.raises(InvalidExpression):
        parse_expression("A + 5", variables=["A"])


def test_undeclared_variable_raises():
    with pytest.raises(InvalidVariable):
        parse_expression("A+C", variables=["A", "B"])


def test_too_many_variables_raises_when_inferred():
    with pytest.raises(TooManyVariables):
        parse_expression("A+B+C+D+E+F+G")  # 7 vars, limit is 6


def test_lowercase_letters_are_rejected():
    with pytest.raises(InvalidExpression):
        parse_expression("a+b")


# ---------------------------------------------------------------------------
# Round-trip stringification
# ---------------------------------------------------------------------------

def test_to_string_round_trip_semantics():
    tree = parse_expression("A'B + AC", variables=["A", "B", "C"])
    s = to_string(tree)
    reparsed = parse_expression(s, variables=["A", "B", "C"])
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                assert _truth(tree, A=a, B=b, C=c) == _truth(reparsed, A=a, B=b, C=c)
