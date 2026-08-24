"""
Phase 1 demo script.

Run with:

    python demo.py

Shows the Boolean engine end-to-end for an expression, plus quick examples
of minterm, maxterm, and truth-table input modes. This exercises exactly
the same public API a future FastAPI route (Phase 3) will call.
"""

from app.boolean_engine import (
    evaluate,
    from_maxterms,
    from_minterms,
    from_truth_table,
    generate_truth_table,
    parse_expression,
    simplify_expression,
    to_string,
)


def print_truth_table(variables, rows):
    header = " ".join(variables) + " | Original | Simplified"
    print(header)
    print("-" * len(header))
    for row in rows:
        bits = " ".join(str(row["inputs"][v]) for v in variables)
        simplified = row["simplified"] if row["simplified"] is not None else "-"
        print(f"{bits} | {row['original']:^8} | {simplified}")


def demo_expression():
    print("=" * 70)
    print("DEMO 1: Boolean expression input")
    print("=" * 70)

    variables = ["A", "B", "C"]
    text = "A'B + AC"
    print(f"Input expression: {text}")

    original = parse_expression(text, variables=variables)
    print(f"Original (parsed & re-rendered): {to_string(original)}")

    result = simplify_expression(original, variables)
    print(f"Simplified: {result['simplified']}")
    print(f"SOP:        {result['sop']}")
    print(f"POS:        {result['pos']}")

    rows = generate_truth_table(variables, original, result["simplified_tree"])
    print()
    print_truth_table(variables, rows)
    print()


def demo_minterms():
    print("=" * 70)
    print("DEMO 2: Minterm input — F(A,B,C) = Sm(1,3,5,7)")
    print("=" * 70)

    variables = ["A", "B", "C"]
    tree = from_minterms(variables, [1, 3, 5, 7])
    result = simplify_expression(tree, variables)
    print(f"Derived expression: {to_string(tree)}")
    print(f"Simplified:         {result['simplified']}")
    print()


def demo_maxterms():
    print("=" * 70)
    print("DEMO 3: Maxterm input — F(A,B,C) = PiM(0,2,4,6)")
    print("=" * 70)

    variables = ["A", "B", "C"]
    tree = from_maxterms(variables, [0, 2, 4, 6])
    result = simplify_expression(tree, variables)
    print(f"Derived expression: {to_string(tree)}")
    print(f"Simplified:         {result['simplified']}")
    print()


def demo_truth_table():
    print("=" * 70)
    print("DEMO 4: Truth-table input")
    print("=" * 70)

    variables = ["A", "B"]
    rows = [
        {"inputs": [0, 0], "output": 0},
        {"inputs": [0, 1], "output": 1},
        {"inputs": [1, 0], "output": 1},
        {"inputs": [1, 1], "output": 0},
    ]
    tree = from_truth_table(variables, rows)
    result = simplify_expression(tree, variables)
    print(f"Derived expression: {to_string(tree)}  (this is XOR, built from AND/OR/NOT only)")
    print(f"Simplified:         {result['simplified']}")
    print()


def demo_direct_evaluation():
    print("=" * 70)
    print("DEMO 5: Direct evaluation")
    print("=" * 70)
    tree = parse_expression("A'B + AC", variables=["A", "B", "C"])
    for assignment in ({"A": 0, "B": 1, "C": 0}, {"A": 1, "B": 0, "C": 1}, {"A": 1, "B": 1, "C": 0}):
        print(f"evaluate(A'B+AC, {assignment}) = {evaluate(tree, assignment)}")
    print()


if __name__ == "__main__":
    demo_expression()
    demo_minterms()
    demo_maxterms()
    demo_truth_table()
    demo_direct_evaluation()
