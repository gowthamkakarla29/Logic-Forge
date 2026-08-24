import pytest

from app.boolean_engine import (
    And,
    Const,
    MissingVariable,
    Not,
    Or,
    Var,
    evaluate,
)


def test_evaluate_var():
    assert evaluate(Var("A"), {"A": 1}) == 1
    assert evaluate(Var("A"), {"A": 0}) == 0


def test_evaluate_const():
    assert evaluate(Const(1), {}) == 1
    assert evaluate(Const(0), {}) == 0


def test_evaluate_not():
    assert evaluate(Not(Var("A")), {"A": 1}) == 0
    assert evaluate(Not(Var("A")), {"A": 0}) == 1


def test_evaluate_and():
    node = And((Var("A"), Var("B")))
    assert evaluate(node, {"A": 1, "B": 1}) == 1
    assert evaluate(node, {"A": 1, "B": 0}) == 0


def test_evaluate_or():
    node = Or((Var("A"), Var("B")))
    assert evaluate(node, {"A": 0, "B": 0}) == 0
    assert evaluate(node, {"A": 1, "B": 0}) == 1


def test_evaluate_n_ary_and():
    node = And((Var("A"), Var("B"), Var("C")))
    assert evaluate(node, {"A": 1, "B": 1, "C": 1}) == 1
    assert evaluate(node, {"A": 1, "B": 1, "C": 0}) == 0


def test_evaluate_nested():
    # F = AB + C'
    node = Or((And((Var("A"), Var("B"))), Not(Var("C"))))
    assert evaluate(node, {"A": 1, "B": 1, "C": 1}) == 1
    assert evaluate(node, {"A": 0, "B": 1, "C": 1}) == 0
    assert evaluate(node, {"A": 0, "B": 0, "C": 0}) == 1


def test_missing_variable_raises():
    node = And((Var("A"), Var("B")))
    with pytest.raises(MissingVariable):
        evaluate(node, {"A": 1})


def test_extra_assignment_keys_are_fine():
    # Assignment can contain more keys than the tree needs.
    node = Var("A")
    assert evaluate(node, {"A": 1, "B": 0, "C": 1}) == 1

from app.boolean_engine import InvalidInputValue

@pytest.mark.parametrize("bad", [2, -1, "1", None, True, False])
def test_evaluate_rejects_non_strict_binary_values(bad):
    with pytest.raises(InvalidInputValue):
        evaluate(Var("A"), {"A": bad})
