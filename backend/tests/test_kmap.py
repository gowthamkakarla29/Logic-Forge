from app.boolean_engine import parse_expression, simplify_expression
from app.boolean_engine.kmap import build_kmap


def test_kmap_for_two_variable_or():
    original = parse_expression('A+B')
    simple = simplify_expression(original, ['A','B'])
    km = build_kmap(['A','B'], original, simple['sop_tree'])
    assert km is not None
    assert len(km['cells']) == 4
    assert sorted(c['index'] for c in km['cells'] if c['value'] == 1) == [1,2,3]
    assert km['simplified_expression'] == simple['sop']


def test_kmap_gray_order_for_four_variables():
    original = parse_expression('AB+CD')
    simple = simplify_expression(original, ['A','B','C','D'])
    km = build_kmap(['A','B','C','D'], original, simple['sop_tree'])
    assert km['row_codes'] == ['00','01','11','10']
    assert km['column_codes'] == ['00','01','11','10']
    assert len(km['cells']) == 16


def test_kmap_groups_cover_only_one_cells():
    original = parse_expression("A'B+AC")
    simple = simplify_expression(original, ['A','B','C'])
    km = build_kmap(['A','B','C'], original, simple['sop_tree'])
    one_indices = {c['index'] for c in km['cells'] if c['value'] == 1}
    covered = {c['index'] for g in km['groups'] for c in g['cells']}
    assert covered == one_indices


def test_kmap_supports_five_variables():
    original = parse_expression('ABCDE')
    simple = simplify_expression(original, ['A','B','C','D','E'])
    km = build_kmap(['A','B','C','D','E'], original, simple['sop_tree'])
    assert km is not None
    assert len(km['row_codes']) == 4
    assert len(km['column_codes']) == 8
    assert len(km['cells']) == 32


def test_kmap_supports_six_variables():
    original = parse_expression('ABCDEF')
    simple = simplify_expression(original, ['A','B','C','D','E','F'])
    km = build_kmap(['A','B','C','D','E','F'], original, simple['sop_tree'])
    assert km is not None
    assert len(km['row_codes']) == 8
    assert len(km['column_codes']) == 8
    assert len(km['cells']) == 64
