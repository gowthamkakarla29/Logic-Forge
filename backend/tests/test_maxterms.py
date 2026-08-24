import pytest

from app.boolean_engine import (
    Const,
    InvalidMaxterm,
    evaluate,
    from_maxterms,
    generate_truth_table,
)


def test_maxterms_reproduce_truth_table():
    # F(A,B,C) = PiM(0,2,4,6) -> zero at indices 0,2,4,6; one elsewhere
    tree = from_maxterms(["A", "B", "C"], [0, 2, 4, 6])
    rows = generate_truth_table(["A", "B", "C"], tree)
    zeros = {tuple(r["inputs"].values()) for r in rows if r["original"] == 0}
    assert zeros == {(0, 0, 0), (0, 1, 0), (1, 0, 0), (1, 1, 0)}


def test_maxterms_with_dont_cares():
    tree = from_maxterms(["A", "B", "C"], [0, 2], dont_cares=[4, 6])
    for m, bits in [(0, (0, 0, 0)), (2, (0, 1, 0))]:
        assignment = dict(zip(["A", "B", "C"], bits))
        assert evaluate(tree, assignment) == 0


def test_maxterm_out_of_range_raises():
    with pytest.raises(InvalidMaxterm):
        from_maxterms(["A", "B", "C"], [8])


def test_duplicate_maxterm_raises():
    with pytest.raises(InvalidMaxterm):
        from_maxterms(["A", "B", "C"], [0, 0, 2])


def test_all_maxterms_gives_constant_zero():
    tree = from_maxterms(["A", "B"], [0, 1, 2, 3])
    assert isinstance(tree, Const)
    assert tree.value == 0


def test_no_maxterms_gives_constant_one():
    tree = from_maxterms(["A", "B"], [])
    assert isinstance(tree, Const)
    assert tree.value == 1


def test_minterm_and_maxterm_are_consistent_for_same_function():
    from app.boolean_engine import from_minterms

    # F = Sm(1,3,5,7) is exactly the complement pattern of PiM(0,2,4,6)
    tree_m = from_minterms(["A", "B", "C"], [1, 3, 5, 7])
    tree_M = from_maxterms(["A", "B", "C"], [0, 2, 4, 6])
    rows_m = generate_truth_table(["A", "B", "C"], tree_m)
    rows_M = generate_truth_table(["A", "B", "C"], tree_M)
    assert [r["original"] for r in rows_m] == [r["original"] for r in rows_M]
