from app.boolean_engine import generate_truth_table, parse_expression, simplify_expression


def test_row_ordering_is_deterministic_msb_first():
    tree = parse_expression("A", variables=["A", "B", "C"])
    # This expression only references A, but the truth table must still be
    # generated over the full declared variable set.
    rows = generate_truth_table(["A", "B", "C"], tree)
    expected_order = [
        {"A": 0, "B": 0, "C": 0},
        {"A": 0, "B": 0, "C": 1},
        {"A": 0, "B": 1, "C": 0},
        {"A": 0, "B": 1, "C": 1},
        {"A": 1, "B": 0, "C": 0},
        {"A": 1, "B": 0, "C": 1},
        {"A": 1, "B": 1, "C": 0},
        {"A": 1, "B": 1, "C": 1},
    ]
    assert [row["inputs"] for row in rows] == expected_order


def test_row_count_is_2_pow_n():
    tree = parse_expression("A+B+C", variables=["A", "B", "C"])
    rows = generate_truth_table(["A", "B", "C"], tree)
    assert len(rows) == 8


def test_known_function_ab_plus_c_not():
    # F = AB + C'
    tree = parse_expression("AB+C'", variables=["A", "B", "C"])
    rows = generate_truth_table(["A", "B", "C"], tree)
    by_inputs = {tuple(r["inputs"].values()): r["original"] for r in rows}
    assert by_inputs[(0, 0, 0)] == 1  # C'=1
    assert by_inputs[(0, 0, 1)] == 0  # AB=0, C'=0
    assert by_inputs[(1, 1, 1)] == 1  # AB=1
    assert by_inputs[(1, 0, 1)] == 0  # AB=0, C'=0


def test_original_and_simplified_columns_independently_populated():
    tree = parse_expression("AB+AB'", variables=["A", "B"])
    result = simplify_expression(tree, ["A", "B"])
    rows = generate_truth_table(["A", "B"], tree, result["simplified_tree"])
    for row in rows:
        assert row["original"] == row["simplified"]
    # sanity: simplified expression really is just "A"
    assert result["simplified"] == "A"
