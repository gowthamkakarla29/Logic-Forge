import pytest

from app.boolean_engine.exceptions import InvalidTruthTable
from app.models.analysis import KMapAnalyzeRequest, KMapInputCell
from app.services.analyze_service import analyze


def req(values):
    return KMapAnalyzeRequest(
        type="kmap",
        variables=["A", "B"],
        cells=[KMapInputCell(index=i, value=v) for i, v in enumerate(values)],
    )


def test_kmap_input_analyzes_and_preserves_dont_care_for_visualization():
    result = analyze(req([0, 1, "x", 1]))
    assert result.input_type == "kmap"
    assert result.simplified_expression == "B"
    assert [cell.value for cell in result.kmap.cells] == [0, 1, "x", 1]
    assert result.verification.all_equivalent is True


def test_kmap_input_all_zero():
    result = analyze(req([0, 0, 0, 0]))
    assert result.simplified_expression == "0"
    assert result.verification.all_equivalent is True


def test_kmap_input_requires_every_index_once():
    bad = KMapAnalyzeRequest(
        type="kmap",
        variables=["A", "B"],
        cells=[KMapInputCell(index=0, value=0)] * 4,
    )
    with pytest.raises(InvalidTruthTable):
        analyze(bad)
