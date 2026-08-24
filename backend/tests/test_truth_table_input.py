import pytest

from app.boolean_engine import (
    Const,
    InvalidInputValue,
    InvalidTruthTable,
    evaluate,
    from_truth_table,
    generate_truth_table,
)


def _rows(*outputs):
    """Helper: build 2**n full rows (n inferred from len(outputs)) for
    variables A, B, C... in standard MSB-first order, with the given
    output column."""
    import itertools
    import math

    n = int(math.log2(len(outputs)))
    variables = ["A", "B", "C", "D", "E", "F"][:n]
    combos = list(itertools.product((0, 1), repeat=n))
    return variables, [
        {"inputs": list(combo), "output": out} for combo, out in zip(combos, outputs)
    ]


def test_truth_table_round_trip():
    # F = AB + C' truth table (A,B,C order, 8 rows)
    # 000:1 001:0 010:1 011:0 100:1 101:0 110:1 111:1
    variables, rows = _rows(1, 0, 1, 0, 1, 0, 1, 1)
    tree = from_truth_table(variables, rows)
    regenerated = generate_truth_table(variables, tree)
    assert [r["original"] for r in regenerated] == [1, 0, 1, 0, 1, 0, 1, 1]


def test_truth_table_with_dont_cares():
    variables, rows = _rows(1, 0, "d", 0, 1, 0, 1, 1)
    tree = from_truth_table(variables, rows)
    # don't-care row (index 2) isn't asserted; check the fixed rows only
    regenerated = generate_truth_table(variables, tree)
    fixed_outputs = [regenerated[i]["original"] for i in (0, 1, 3, 4, 5, 6, 7)]
    assert fixed_outputs == [1, 0, 0, 1, 0, 1, 1]


def test_wrong_row_count_raises():
    variables = ["A", "B", "C"]
    rows = [{"inputs": [0, 0, 0], "output": 0}]  # only 1 of 8 rows
    with pytest.raises(InvalidTruthTable):
        from_truth_table(variables, rows)


def test_wrong_row_length_raises():
    variables, rows = _rows(0, 0, 0, 0)  # 2 variables
    rows[0]["inputs"] = [0, 0, 0]  # corrupt one row to have 3 values
    with pytest.raises(InvalidTruthTable):
        from_truth_table(variables, rows)


def test_duplicate_row_raises():
    variables, rows = _rows(0, 0, 0, 0)
    rows[1] = dict(rows[0])  # duplicate the first row, dropping another
    with pytest.raises(InvalidTruthTable):
        from_truth_table(variables, rows)


def test_invalid_input_bit_raises():
    variables, rows = _rows(0, 0, 0, 0)
    rows[0]["inputs"] = [2, 0]  # invalid bit
    with pytest.raises(InvalidInputValue):
        from_truth_table(variables, rows)


def test_invalid_output_value_raises():
    variables, rows = _rows(0, 0, 0, 0)
    rows[0]["output"] = 7
    with pytest.raises(InvalidInputValue):
        from_truth_table(variables, rows)


def test_all_zero_truth_table():
    variables, rows = _rows(0, 0, 0, 0)
    tree = from_truth_table(variables, rows)
    assert isinstance(tree, Const) and tree.value == 0


def test_all_one_truth_table():
    variables, rows = _rows(1, 1, 1, 1)
    tree = from_truth_table(variables, rows)
    assert isinstance(tree, Const) and tree.value == 1
