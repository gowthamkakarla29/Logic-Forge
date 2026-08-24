import pytest

from app.boolean_engine import (
    Const,
    InvalidMinterm,
    evaluate,
    from_minterms,
    generate_truth_table,
)


def test_minterms_reproduce_truth_table():
    # F(A,B,C) = Sm(1,3,5,7)
    tree = from_minterms(["A", "B", "C"], [1, 3, 5, 7])
    rows = generate_truth_table(["A", "B", "C"], tree)
    ones = {tuple(r["inputs"].values()) for r in rows if r["original"] == 1}
    assert ones == {(0, 0, 1), (0, 1, 1), (1, 0, 1), (1, 1, 1)}


def test_minterms_with_dont_cares():
    tree = from_minterms(["A", "B", "C"], [1, 3, 5, 7], dont_cares=[0, 2])
    # don't-cares aren't asserted either way, but 1/3/5/7 must still be 1
    for m, bits in [(1, (0, 0, 1)), (3, (0, 1, 1)), (5, (1, 0, 1)), (7, (1, 1, 1))]:
        assignment = dict(zip(["A", "B", "C"], bits))
        assert evaluate(tree, assignment) == 1


def test_minterm_out_of_range_raises():
    with pytest.raises(InvalidMinterm):
        from_minterms(["A", "B", "C"], [8])  # max valid index is 7


def test_duplicate_minterm_raises():
    with pytest.raises(InvalidMinterm):
        from_minterms(["A", "B", "C"], [1, 1, 3])


def test_minterm_dont_care_conflict_raises():
    with pytest.raises(InvalidMinterm):
        from_minterms(["A", "B", "C"], [1, 3], dont_cares=[1])


def test_all_zero_function():
    tree = from_minterms(["A", "B"], [])
    assert isinstance(tree, Const)
    assert tree.value == 0
    rows = generate_truth_table(["A", "B"], tree)
    assert all(r["original"] == 0 for r in rows)


def test_all_one_function():
    tree = from_minterms(["A", "B"], [0, 1, 2, 3])
    assert isinstance(tree, Const)
    assert tree.value == 1
    rows = generate_truth_table(["A", "B"], tree)
    assert all(r["original"] == 1 for r in rows)
