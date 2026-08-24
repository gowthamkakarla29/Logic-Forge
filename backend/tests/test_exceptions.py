import pytest

from app.boolean_engine import (
    BooleanEngineError,
    InvalidExpression,
    InvalidInputValue,
    InvalidMaxterm,
    InvalidMinterm,
    InvalidTruthTable,
    InvalidVariable,
    MissingVariable,
    TooManyVariables,
    evaluate,
    from_maxterms,
    from_minterms,
    from_truth_table,
    parse_expression,
    validate_variables,
)


@pytest.mark.parametrize(
    "exc_cls",
    [
        InvalidExpression,
        InvalidVariable,
        InvalidMinterm,
        InvalidMaxterm,
        InvalidTruthTable,
        TooManyVariables,
        MissingVariable,
        InvalidInputValue,
    ],
)
def test_all_exception_types_are_boolean_engine_errors(exc_cls):
    assert issubclass(exc_cls, BooleanEngineError)


def test_no_variables_raises_invalid_variable():
    with pytest.raises(InvalidVariable):
        validate_variables([])


def test_too_many_variables_explicit():
    with pytest.raises(TooManyVariables):
        validate_variables(["A", "B", "C", "D", "E", "F", "G"])


def test_reserved_keyword_as_variable_raises():
    with pytest.raises(InvalidVariable):
        validate_variables(["AND", "B"], strict_single_letter=True)


def test_duplicate_variable_names_raise():
    with pytest.raises(InvalidVariable):
        validate_variables(["A", "A"])


def test_malformed_input_never_crashes_with_raw_python_exception():
    """Malformed input should always surface as a BooleanEngineError
    subtype, never a bare KeyError/IndexError/TypeError escaping the
    engine."""
    bad_inputs = [
        lambda: parse_expression("A + )"),
        lambda: parse_expression("@#$"),
        lambda: from_minterms(["A", "B"], [99]),
        lambda: from_maxterms(["A", "B"], [-1]),
        lambda: from_truth_table(["A", "B"], [{"inputs": [0], "output": 0}]),
        lambda: evaluate(parse_expression("A+B", variables=["A", "B"]), {"A": 1}),
    ]
    for fn in bad_inputs:
        with pytest.raises(BooleanEngineError):
            fn()
